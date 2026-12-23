
    // Giữ token do LanNode cấp và dùng cùng origin cho mọi thao tác.
    
    const $ = (s) => document.querySelector(s);
    let initial = true,
      polling = false;
    let latestStatus;
    const labels = {
      QUEUED:"Chờ lượt", RECOVERY:"Phục hồi", FAILED:"Thất bại",
      PAUSED: "Tạm dừng",
      DOWNLOADING: "Đang tải",
      WAITING: "Chờ nguồn",
      VERIFYING: "Kiểm tra",
      COMPLETED: "Hoàn tất",
      ERROR: "Có lỗi",
      CANCELLING: "Đang hủy",
      CANCELLED: "Đã hủy",
    };
    const esc = (s) =>
      String(s).replace(
        /[&<>"']/g,
        (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
      );
    const size = (n) =>
      n < 1024
        ? n + " B"
        : n < 1048576
          ? (n / 1024).toFixed(1) + " KiB"
          : n < 1073741824
            ? (n / 1048576).toFixed(1) + " MiB"
            : (n / 1073741824).toFixed(2) + " GiB";
    function notice(text, error = false) {
      $("#notice").textContent = text;
      clearTimeout(notice.timer);
      if (!error) notice.timer = setTimeout(() => ($("#notice").textContent = ""), 4500);
      $("#notice").className = "notice" + (error ? " error" : "");
    }
    async function api(path, data) {
      const sentToken = TOKEN;
      const request = (token) => fetch("/api/" + path, {
        method: data === undefined ? "GET" : "POST",
        headers: { "X-Lan-Token": token, "Content-Type": "application/x-www-form-urlencoded" },
        body: data === undefined ? undefined : new URLSearchParams(data),
      });
      let r = await request(sentToken);
      if (data === undefined && r.status === 403) {
        try {
          if (TOKEN === sentToken) {
            const page = await fetch("/", { cache: "no-store" });
            if (page.ok) {
              const doc = new DOMParser().parseFromString(await page.text(), "text/html");
              const renewed = doc.querySelector('meta[name="lan-token"]')?.content;
              if (renewed) TOKEN = renewed;
            }
          }
          if (TOKEN !== sentToken) r = await request(TOKEN);
        } catch (_) { /* Keep the original authorization error on refresh failure. */ }
      }
      const result = await r.json();
      if (!r.ok) throw Error(result.error || "HTTP " + r.status);
      return result;
    }
    async function action(button, fn) {
      if (button?.dataset.busy) return;
      if (button) { button.dataset.busy="true"; button.disabled = true; }
      try {
        await fn();
      } catch (e) {
        notice(e.message, true);
      } finally {
        if (button) { delete button.dataset.busy; button.disabled = false; }
      }
    }
    $("#findPeers").onclick = (e) =>
      action(e.target, async () => {
        notice("Đang tìm node qua UDP…");
        const result = await api("discover-peers", { ports: $("#discoveryPorts").value });
        const existing = $("#peers")
          .value.split("\n")
          .map((v) => v.trim())
          .filter(Boolean);
        $("#peers").value = [...new Set([...existing, ...result.peers])].join("\n");
        notice(
          "Tìm thấy " +
            result.peers.length +
            " node. Nhấn Lưu nguồn rồi Tìm tệp. UDP có thể bị mạng chặn; vẫn có thể nhập IP thủ công.",
        );
      });
    $("#peersForm").onsubmit = (e) => {
      e.preventDefault();
      action(e.submitter, async () => {
        await api("peers", { peers: $("#peers").value });
        clearCatalog();
        notice("Đã lưu nguồn. Nhấn Tìm tệp để cập nhật danh sách.");
        await refresh();
      });
    };
    $("#settingsForm").onsubmit = (e) => {
      e.preventDefault();
      action(e.submitter, async () => {
        await api("settings", { scheduler: $("#scheduler").value, downloadLimitKiB: $("#downloadLimit").value });
        notice("Đã lưu cách chọn khối và giới hạn tốc độ. Áp dụng cho các phiên đang chạy.");
        await refresh();
      });
    };
    $("#exportReport").onclick = (e) =>
      action(e.target, async () => {
        const report = await api("report");
        const url = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], { type: "application/json" }));
        const link = document.createElement("a");
        link.href = url;
        link.download = "lan-evidence-" + new Date().toISOString().replace(/[:.]/g, "-") + ".json";
        document.body.appendChild(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
        notice("Đã xuất trạng thái, thống kê và nhật ký hiện có.");
      });
    const pathInput = $("#path"), pickerButton = $("#pickFile"), publishButton = $("#publishFile");
    function showChoice(file) {
      const manual = pathInput.value.trim().length > 0;
      const ext = file?.name.match(/\.([^.]+)$/)?.[1];
      text("#pickedName", file?.name || (manual ? "Đường dẫn nhập tay" : "Chưa chọn tệp"));
      text("#pickedMeta", file ? size(file.size) + " · " + (ext ? ext.toUpperCase() : "Không có phần mở rộng")
        : manual ? "Kiểm tra đường dẫn trước khi công bố." : "Hỗ trợ mọi định dạng, tối đa 100 GiB.");
      text("#pickFile span", manual ? "Chọn lại" : "Chọn tệp");
      text("#pickNote", "Chỉ chia sẻ sau khi bạn bấm Công bố tệp.");
      publishButton.disabled = !manual;
    }
    pathInput.oninput = () => showChoice(null);
    async function shareAction(fn) {
      if (pickerButton.disabled) return;
      pickerButton.disabled = publishButton.disabled = pathInput.disabled = true;
      try { await fn(); }
      catch (e) { text("#pickNote", e.message); notice(e.message, true); }
      finally {
        pickerButton.disabled = pathInput.disabled = false;
        publishButton.disabled = !pathInput.value.trim();
      }
    }
    pickerButton.onclick = () => shareAction(async () => {
      text("#pickNote", "Đang chờ bạn chọn tệp trên máy chạy node…");
      const file = await api("pick-file", {});
      if (file.cancelled) { text("#pickNote", "Đã hủy chọn. Chưa công bố tệp mới."); return; }
      pathInput.value = file.path;
      showChoice(file);
    });
    $("#shareForm").onsubmit = (e) => {
      e.preventDefault();
      if (!pathInput.value.trim()) return;
      shareAction(async () => {
        text("#pickNote", "Đang tính SHA-256, vui lòng chờ…");
        const f = await api("share", { path: pathInput.value });
        notice("Đã công bố " + f.name);
        pathInput.value = "";
        showChoice(null);
        await refresh();
      });
    };
    const icons = {
      menu: "M3 5h18M3 12h18M3 19h18",
      reload: "M20 10a8 8 0 1 0 0 5M20 4v6h-6",
      search: "M16 16l5 5M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0",
      save: "M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5",
      server: "M3 4h18v6H3zM3 14h18v6H3zM6 7h2m-2 10h2",
      speed: "M3 17a10 10 0 1 1 18 0M12 15l5-6",
      done: "M3 12l6 6L21 5",
      image: "M3 3h18v18H3zM3 17l6-6 5 5 3-3 4 4",
      logo: "M3 8 12 3 21 8 12 13ZM3 12 12 17 21 12M3 16 12 21 21 16",
      home: "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
      network: "M9 3h6v5H9zM2 16h6v5H2zM16 16h6v5h-6zM12 8v4M5 16v-4h14v4",
      file: "M6 2h8l5 5v15H5V2ZM14 2v6h5M9 13h6M9 17h4",
      send: "M3 12 21 3 14 21 11 13ZM11 13 21 3",
      log: "M4 4h16v16H4zM8 9l3 3-3 3M13 15h3",
      settings: "M3 7h4m4 0h10M3 17h10m4 0h4M7 5h4v4H7zM13 15h4v4h-4z",
      moon: "M21 14A9 9 0 0 1 10 3a9 9 0 1 0 11 11Z",
      sun: "M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0",
      screen: "M2 4h20v13H2zM12 17v4M8 21h8",
      arrow: "M5 12h14m-6-6 6 6-6 6",
    };
    function icon(k) {
      return (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="' +
        icons[k] +
        '"/></svg>'
      );
    }
    document.querySelectorAll("[data-i]").forEach((x) => (x.outerHTML = icon(x.dataset.i)));

    const names = ["Tổng quan", "Truyền tệp", "Nguồn trong LAN", "Chia sẻ tệp", "Nhật ký mạng", "Cài đặt","Thiết bị trong LAN","Hàng đợi tải","Lịch sử truyền","Hiệu năng","Mô phỏng mạng"];
    const body = document.body,
      demo = () => body.classList.contains("project");
    let page = 0,
      chosen = "",
      catalog = null,
      frozen = false,
      connected = false;
    const samples = new Map();
    // Một nhịp duy nhất sau khi API xác nhận thêm byte của nguồn trong cùng tiến trình.
    const pulses = new WeakMap();
    function observeTransfers(next, previous) {
      const now = performance.now();
      for (const job of next.jobs) {
        const old = previous?.jobs.find((x) => x.id === job.id);
        if (!old || job.state !== "DOWNLOADING" || old.state !== "DOWNLOADING") continue;
        for (const peer of job.sourceDetails) {
          const prior = old.sourceDetails.find((p) => p.peer === peer.peer);
          if (prior && peer.processBytes > prior.processBytes && ["REQUESTING", "RESPONDED"].includes(peer.state))
            pulses.set(peer, now);
        }
      }
    }
    const put = (q, html) => {
      const el = $(q);
      if (el._html !== html) {
        el.innerHTML = html;
        el._html = html;
      }
    };
    const text = (q, t) => ($(q).textContent = t);
    $("#nav").innerHTML = names
      .map(
        (n, i) =>
          '<button title="' +
          n +
          '" data-go="' +
          i +
          '">' +
          icon(["home", "file", "network", "send", "log", "settings","network","file","log","network","network"][i]) +
          "<span>" +
          n +
          "</span></button>",
      )
      .join("");

    let directoryTimer;const observedDeviceNames=new Map();
    async function loadDirectory() {
      const [local, listing] = await Promise.all([api("device-info"), api("devices")]);
      if(local.automatic && $("#devicePorts").value==="8081-8083")$("#devicePorts").value="18081-18083";
      if(local.automatic && $("#discoveryPorts").value==="8080-8090")$("#discoveryPorts").value="18081-18083";
      text("#localDevice", local.name + " · " + local.ipv4.join(", ") + " · " + local.scheme.toUpperCase() + " · cổng " + local.port);
      $("#autoDevices").checked = listing.auto;
      text("#deviceCounts", listing.devices.filter(d=>d.status==="ONLINE").length+" vừa phản hồi · "+listing.devices.filter(d=>d.status==="EXPIRED").length+" hết hạn quan sát");
      const list=$("#deviceList"), open=new Set([...list.querySelectorAll("details[open]")].map(el=>el.dataset.id));
      list.replaceChildren();
      for(const d of listing.devices) {
        observedDeviceNames.set(d.endpoint,d.name);
        if($("#deviceFilter").value && $("#deviceFilter").value!==d.status) continue;
        if(!(d.name+" "+d.endpoint).toLocaleLowerCase().includes($("#deviceQuery").value.toLocaleLowerCase())) continue;
        const card=document.createElement("article");
        const heading=document.createElement("h3"), status=document.createElement("strong"), endpoint=document.createElement("p");
        heading.textContent="▣ "+d.name; status.textContent=d.status; status.dataset.state=d.status;
        endpoint.textContent=d.endpoint+" · Lần cuối "+new Date(d.last).toLocaleTimeString("vi-VN");
        const details=document.createElement("details"),summary=document.createElement("summary"),info=document.createElement("p");
        summary.textContent="Xem chi tiết"; details.dataset.id=d.deviceId+d.instanceId; details.open=open.has(details.dataset.id);
        info.textContent="Discovery v"+d.version+" · ID "+d.deviceId+" · Phiên "+d.instanceId+" · Lần đầu "+new Date(d.first).toLocaleString("vi-VN")+(d.collision?" · Xung đột định danh":"")+(d.restarted?" · Đã khởi động lại":"");
        details.append(summary,info);details.ontoggle=()=>{if(details.open)text("#deviceDetails",d.name+" · "+d.endpoint+" · "+d.status+" · "+info.textContent);};
        const add=document.createElement("button"); add.textContent="Thêm làm nguồn";
        add.onclick=()=>action(add,async()=>{if(d.status!=="ONLINE") await api("devices/verify",{endpoint:d.endpoint});const current=await api("status"); await api("peers",{peers:[...new Set([...current.peers,d.endpoint])].join("\n")}); notice("Đã thêm nguồn "+d.endpoint);});
        const pair=document.createElement("button");pair.textContent="Ghép nối";
        pair.disabled=!(local.automatic||local.scheme==="https")||!d.endpoint.startsWith("https://");
        if(pair.disabled)pair.title="Ghép nối sử dụng ở chế độ bảo mật HTTPS";
        pair.onclick=()=>action(pair,async()=>{await api("pairing/request",{endpoint:d.endpoint});await loadPairing();});
        card.append(heading,status,endpoint,details,pair,add); list.append(card);
      }
      if(!list.childElementCount) list.textContent="Chưa có thiết bị phù hợp.";
    }
    $("#scanDevices").onclick=e=>action(e.target,async()=>{await api("devices/refresh",{ports:$("#devicePorts").value});await loadDirectory();});
    $("#renameDevice").onclick=e=>action(e.target,async()=>{await api("device-name",{name:$("#deviceName").value});await loadDirectory();});
    $("#autoDevices").onchange=e=>action(e.target,async()=>{await api("devices/auto",{enabled:e.target.checked,ports:$("#devicePorts").value});await loadDirectory();});
    $("#deviceQuery").oninput=$("#deviceFilter").onchange=()=>action(null,loadDirectory);
    const deviceNav=document.querySelector('#nav [data-go="6"]');
    window.LanSidebar?.mount();
    // Navigation indexes identify pages, independent of visual order.
    async function loadPairing() {
      const state=await api("pairing");
      $("#pairNotice").textContent=state.automatic
        ? "Đối chiếu mã J-PAKE. Tệp truyền qua HTTPS/mTLS sau khi xác thực."
        : state.enabled ? "Ghép nối bằng chứng thư mTLS đã xác minh" : "Bật HTTPS và mTLS để ghép nối. Chế độ HTTP học tập dùng dữ liệu mẫu trong môi trường cô lập.";
      $("#trustedOnly").checked=state.restricted;
      $("#trustedOnly").disabled=!state.enabled||!!state.automatic;
      $("#pairEndpoint").disabled=$("#sendPair").disabled=!state.enabled;
      const locks=state.locks||[];
      const lockSummary=$("#pairLockSummary");
      if(locks.length)lockSummary.dataset.unlock=Math.max(...locks.map(x=>x.until));
      else {delete lockSummary.dataset.unlock;lockSummary.textContent="";}
      const list=$("#pairRequests"),priorScroll=list.scrollTop;list.replaceChildren();
      const incoming=state.requests.filter(r=>r.incoming&&r.state==="PENDING").length;
      deviceNav.title=incoming ? incoming+" yêu cầu ghép nối đang chờ" : "Thiết bị trong LAN";
      deviceNav.querySelector("span").textContent="Thiết bị trong LAN"+(incoming?" ("+incoming+")":"");
      text("#pairCount",incoming ? incoming+" yêu cầu ghép nối đang chờ" : "Thiết bị tin cậy");
      for(const row of [...state.requests].reverse()) {
        const card=document.createElement("article"), title=document.createElement("h3"),info=document.createElement("p");
        const labels={PENDING:"Đang chờ",ACCEPTED:"Đã ghép nối",REJECTED:"Đã từ chối",EXPIRED:"Đã hết hạn",REVOKED:"Đã thu hồi"};
        title.textContent=row.name+" · "+(labels[row.state]||row.state);
        info.textContent="ID "+row.device+" · Khóa "+row.fingerprint;
        card.append(title,info);
        if(row.reason){const reason=document.createElement("p");reason.textContent=row.reason;card.append(reason);}
        if(row.lockedUntil>Date.now()){
          const locked=document.createElement("p");locked.className="pairWarning";locked.dataset.unlock=row.lockedUntil;
          card.append(locked);
        }
        if(row.state==="PENDING") {
          const code=document.createElement("p");
          if(row.code){code.className="pairCode";code.textContent=row.code;}
          else code.textContent="Nhập mã 6 số đang hiển thị trên máy gửi";
          const countdown=document.createElement("p");countdown.dataset.deadline=row.expires;
          const tries=document.createElement("p");tries.textContent="Còn "+(row.remainingAttempts??3)+" lần nhập mã";
          card.append(code,countdown,tries);
          if(row.incoming) {
            const accept=document.createElement("button");accept.textContent="Đối chiếu và chấp nhận";
            accept.disabled=row.lockedUntil>Date.now();
            accept.onclick=()=>{$("#pairDialog").dataset.id=row.id;text("#pairDialogName",row.name);$("#confirmCode").value="";$("#pairDialog").showModal();};
            const reject=document.createElement("button");reject.textContent="Từ chối";
            reject.onclick=()=>action(reject,async()=>{await api("pairing/decide",{id:row.id,accept:false});await loadPairing();});
            card.append(accept,reject);
          } else if(!row.automatic) {
            const poll=document.createElement("button");poll.textContent="Kiểm tra phản hồi";
            poll.onclick=()=>action(poll,async()=>{await api("pairing/poll",{id:row.id});await loadPairing();});
            card.append(poll);
          }
        }
        list.append(card);
      }
      list.scrollTop=priorScroll;
      const trust=$("#trustedList"),priorTrustScroll=trust.scrollTop;trust.replaceChildren();
      text("#trustedCount",Object.keys(state.trusted).length+" thiết bị tin cậy");
      for(const [id,pin] of Object.entries(state.trusted)) {
        const item=document.createElement("article"),info=document.createElement("p"),revoke=document.createElement("button");
        info.textContent=id+" · Khóa "+pin;revoke.textContent="Hủy tin cậy";
        revoke.onclick=()=>{$("#revokeDialog").dataset.device=id;text("#revokeName",id);$("#revokeDialog").showModal();};
        item.append(info,revoke);trust.append(item);
      }
      for(const revocation of state.revocations||[]){
        const row=document.createElement("p");
        row.className=revocation.state==="PENDING"?"pairWarning":"";
        row.textContent=revocation.device+" · "+(revocation.state==="PENDING"?"Đã chặn tại máy này · Chờ đối tác kết nối để thu hồi hai chiều":"Đã thu hồi quyền");
        trust.append(row);
      }
      trust.scrollTop=priorTrustScroll;
      updatePairTimers();
    }
    function updatePairTimers(){
      document.querySelectorAll("[data-deadline]").forEach(el=>el.textContent="Mã hết hạn sau "+Math.max(0,Math.ceil((Number(el.dataset.deadline)-Date.now())/1000))+" giây");
      document.querySelectorAll("[data-unlock]").forEach(el=>el.textContent="Tạm khóa · thử lại sau "+Math.max(0,Math.ceil((Number(el.dataset.unlock)-Date.now())/1000))+" giây");
    }
    setInterval(updatePairTimers,1000);
    $("#confirmRevoke").onclick=e=>action(e.target,async()=>{await api("pairing/revoke",{device:$("#revokeDialog").dataset.device});$("#revokeDialog").close();await loadPairing();});
    $("#cancelRevoke").onclick=()=>$("#revokeDialog").close();
    $("#sendPair").onclick=e=>action(e.target,async()=>{await api("pairing/request",{endpoint:$("#pairEndpoint").value});await loadPairing();});
    $("#trustedOnly").onchange=e=>action(e.target,async()=>{try{await api("pairing/policy",{restricted:e.target.checked});}finally{await loadPairing();}});
    $("#acceptPair").onclick=e=>action(e.target,async()=>{await api("pairing/decide",{id:$("#pairDialog").dataset.id,code:$("#confirmCode").value,accept:true});$("#pairDialog").close();await loadPairing();});
    $("#closePair").onclick=()=>$("#pairDialog").close();
    // Pairing refresh is event-driven; live.js owns the single fallback timer.
    const marked = new Set();
    $("#catalog").addEventListener("change",e=>{
      const id=e.target.dataset.enqueueSelect;
      if(id) e.target.checked ? marked.add(id) : marked.delete(id);
    });
    $("#localTheme").onclick=()=>$("#theme").click();
    $("#localNav").onclick=()=>$("#fold").click();
    $("#historyFilter").onreset=()=>queueMicrotask(()=>{historyPageNumber=1;action(null,loadHistory);});
    const filterShares=()=>{
      const q=$("#shareQuery").value.trim().toLocaleLowerCase("vi");
      for(const row of document.querySelectorAll("#shared .file")) row.hidden=!row.textContent.toLocaleLowerCase("vi").includes(q);
    };
    $("#shareQuery").oninput=filterShares;
    const fileFilter = $("#fileFilter");
    fileFilter.oninput = () => {
      const key = fileFilter.value.trim().toLocaleLowerCase("vi");
      document.querySelectorAll("#catalog article").forEach(card => {
        card.hidden = !card.textContent.toLocaleLowerCase("vi").includes(key);
      });
    };
    function go(n) {
      clearInterval(directoryTimer);
      if(n===4||n===1&&window.LanDashboard?.state()?.jobsTruncated)action(null,refresh);
      if(n===9)action(null,loadPerformance);
      if(n===7)action(null,loadQueue);if(n===8)action(null,loadHistory);
      if(n===6){action(null,loadPairing);action(null,loadDirectory);}
      window.LanSidebar?.select(n);
      page = n;document.body.dataset.page=n;if(n===0)window.LanDashboard?.render();window.LanNetwork?.navigate(n);
      $("#metrics").hidden=n===7||n===8||n===9;
      text("h1", demo() ? "Trình diễn" : names[n]);
      document.querySelectorAll("#nav [data-go]").forEach((b, i) => b.classList.toggle("sel", Number(b.dataset.go) === n));
      document
        .querySelectorAll("[data-pages]")
        .forEach((el) => (el.hidden = !(n===10 ? el.dataset.pages==="10" : el.dataset.pages!=="10" && el.dataset.pages.includes(String(n)))));
      $(".side").hidden = !$(".side section:not([hidden])");
      $("#mini").hidden = !demo();
      if (latestStatus) paint(latestStatus);
      window.scrollTo(0, 0);
    }
    $("#fold").onclick = () => window.LanSidebar?.toggleSidebar();
    function updateFullscreen(){
      $("#full").hidden = !demo() || !document.fullscreenEnabled;
      $("#full").textContent = document.fullscreenElement ? "Thu nhỏ" : "Toàn màn hình";
    }
    document.addEventListener("fullscreenchange", updateFullscreen);
    $("#full").onclick = async () => {
      try {
        if (document.fullscreenElement) await document.exitFullscreen();
        else await document.documentElement.requestFullscreen();
      } catch { notice("Không thể đổi toàn màn hình. Hãy thử F11.", true); }
    };
    function mode() {
      updateFullscreen();
      if(!demo() && document.fullscreenElement) document.exitFullscreen().catch(()=>{});
      $("#theme").innerHTML = icon(body.classList.contains("dark") ? "sun" : "moon");
      $("#show").innerHTML = icon("screen") + (demo() ? "Thoát trình diễn" : "Trình diễn");
    }
    try {
      body.classList.toggle("dark", localStorage.getItem("theme") === "dark");
    } catch {}
    $("#theme").onclick = () => {
      body.classList.toggle("dark");
      mode();
      try {
        localStorage.setItem("theme", body.classList.contains("dark") ? "dark" : "light");
      } catch {}
    };
    let previousPage;
    $("#show").onclick = () => {
      if (!demo()) previousPage = page;
      body.classList.toggle("project");
      mode();
      go(demo() ? 0 : previousPage);
    };
    document.onkeydown = (e) => {
      if (e.key === "Escape" && demo()) $("#show").click();
    };
    $("#reload").onclick = () => refresh();
    $("#pick").onchange = (e) => {
      chosen = e.target.value;
      window.LanDashboard?.select(chosen);
      paint(latestStatus);
    };
    function clearCatalog() {
      catalog = null;
      fileFilter.hidden=true; put("#catalog", '<div class="empty">Tìm tệp để cập nhật danh sách.</div>');
      put("#health", "");
    }
    async function clip(t) {
      try {
        await navigator.clipboard.writeText(t);
        notice("Đã sao chép.");
      } catch {
        prompt("Sao chép nội dung", t);
      }
    }
    document.addEventListener("click", (e) => {
      const b = e.target.closest("button");
      if (!b) return;
      if (b.dataset.go) go(+b.dataset.go);
      if (b.dataset.copy) clip(b.dataset.copy);
      if (b.dataset.find) $("#discover").click();
    });
    $("#discover").onclick = (e) =>
      action(e.currentTarget, async () => {
        notice("Đang liên hệ các nguồn…");
        const result = await api("discover", {});
        catalog = result;
        fileFilter.hidden = !result.files.length;
        $("#catalog").innerHTML =
          result.files
            .map(
              (
                f,
              ) => `<article class="file"><div class="row"><div class="icon">${fileGlyph(f.name)}</div><input type="checkbox" data-enqueue-select="${esc(f.id)}" aria-label="Chọn tệp"><div class="grow"><h3 title="${esc(f.name)}">${esc(f.name)}</h3><small>${size(f.size)} · ${f.chunks} khối · ${f.sources.length} nguồn</small></div><button data-download="${esc(f.id)}">Tải tệp</button><button data-saveas="${esc(f.id)}">Lưu tên khác</button></div>
 <div class="row"><small>SHA-256 · ${esc(f.id.slice(0, 12))}…</small><button data-copy="${esc(f.id)}">Sao chép SHA-256</button></div>
 <details><summary>Chi tiết</summary><div class="hash">${esc(f.id)}</div>${f.sources.map(esc).join("<br>")}</details></article>`,
            )
            .join("") || '<div class="empty">Không tìm thấy tệp. Kiểm tra địa chỉ và quyền chia sẻ.</div>';
        if(result.files.length)$("#catalog").insertAdjacentHTML("afterbegin",'<div class="actions"><button id="enqueueSelected">Thêm các tệp đã chọn</button><button id="selectAllFiles">Chọn tất cả</button><button id="unmark">Bỏ chọn</button></div>');
        for(const box of document.querySelectorAll("#catalog [data-enqueue-select]"))box.checked=marked.has(box.dataset.enqueueSelect);
        fileFilter.oninput();
        $("#health").innerHTML = result.health
          .map((p) => "<p>" + esc(p.peer) + " · " + (p.online ? p.files + " tệp" : esc(p.error)) + "</p>")
          .join("");
        notice("Tìm thấy " + result.files.length + " tệp.");
        paint(latestStatus);
        window.scrollTo(0, 0);
      });
    document.addEventListener("click", (e) => {
      const b = e.target.closest("button[data-download],button[data-job],button[data-sharing]");
      if (!b) return;
      action(b, async () => {
        if (b.dataset.sharing) {
          await api("sharing", { id: b.dataset.sharing, enabled: b.dataset.enabled });
          notice(
            b.dataset.enabled === "true"
              ? "Đã bật chia sẻ tệp."
              : "Đã ngừng chia sẻ tệp; dữ liệu trên đĩa được giữ nguyên.",
          );
        } else if (b.dataset.download) {
          await enqueueFile(b.dataset.download);
          chosen = b.dataset.download;
          window.LanDashboard?.select(chosen);
          go(7);
          notice("Đã bắt đầu tải. Tiến độ được lưu theo từng khối.");
        } else {
          const operation = b.dataset.action;
          if (operation === "cleanup" && !confirm("Dọn các khối tạm và giữ tệp hoàn tất?")) return;
          if (
            operation === "cancel" &&
            !confirm("Hủy phiên tải này? Các khối đã xác minh sẽ được giữ lại.")
          )
            return;
          if (
            operation === "remove" &&
            !confirm("Xóa lịch sử phiên và các khối tạm? Tệp tải hoàn tất được giữ nguyên.")
          )
            return;
          await api(operation, { id: b.dataset.job });
          if (operation === "cancel") notice("Đã yêu cầu hủy. Chờ phiên dừng hẳn trước khi xóa.");
          if (operation === "remove") notice("Đã xóa phiên và khối tạm. Tệp hoàn tất (nếu có) vẫn được giữ.");
        }
        await refresh();
      });
    });
    function sharingButton(id, enabled) {
      return `<button class="secondary" data-sharing="${id}" data-enabled="${!enabled}">${enabled ? "Ngừng chia sẻ" : "Bật chia sẻ"}</button>`;
    }
    function jobActions(j) {
      if (j.running)
        return j.state === "CANCELLING"
          ? ""
          : `<div class="actions"><button class="secondary" data-job="${j.id}" data-action="cancel">Hủy tải</button></div>`;
      return `<div class="actions">${!["COMPLETED", "CANCELLED"].includes(j.state) ? `<button class="secondary" data-job="${j.id}" data-action="cancel">Hủy tải</button>` : ""}<button class="secondary" data-job="${j.id}" data-action="remove">Xóa phiên</button></div>`;
    }

    const states = {
      UNKNOWN: "Chưa quan sát",
      REQUESTING: "Đang yêu cầu",
      RESPONDED: "Đã phản hồi",
      FAILED: "Yêu cầu lỗi",
    };
    const colors = (i) =>
      ["var(--a)", "var(--b)", "#db6b2b", "#db4490"][i] || "hsl(" + ((i * 137) % 360) + " 62% 48%)";
    function nodeName(port) {
      return { 8081: "A", 8082: "B", 8083: "R", 18081: "A", 18082: "B", 18083: "R" }[port] || ":" + port;
    }
    function nodeRole(port) {
      const key = nodeName(port);
      return { A:"Source A", B:"Source B", R:"Receiver R" }[key] || "Node";
    }
    function identifyNode(port) {
      const key = nodeName(port);
      const title = nodeRole(port) + " · " + port + " | LAN Transfer Pro · Nhóm 6";
      if (document.title !== title) document.title = title;
      const color = { A:"#1857ce", B:"#7338c5", R:"#007260" }[key];
      const mark = color ? '<span class="node-mark" style="--node-color:' + color + '">' + key + '</span>' : "";
      put("#online", mark + '<i class="dot"></i> ' + nodeRole(port) + " · " + esc(location.host));
    }
    function peerName(p) {
      try {
        const u = new URL(p);
        const port = u.port || (u.protocol === "https:" ? "443" : "80");
        return ["8081", "8082", "8083", "18081", "18082", "18083"].includes(port) ? "Node " + nodeName(port) : u.host;
      } catch {
        return p;
      }
    }
    // Đối chiếu nguồn cấu hình và quan sát trong phiên được chọn.
    function network(s, j) {
      const peers = new Map(s.peers.map((peer) => [peer, { peer, state: "UNKNOWN" }]));
      for (const job of j ? [j] : s.jobs)
        for (const p of job.sourceDetails) {
          const prev = peers.get(p.peer);
          if (
            !prev ||
            p.state === "REQUESTING" ||
            (prev.state !== "REQUESTING" && (!("bytes" in prev) || p.observedAt > prev.observedAt))
          )
            peers.set(p.peer, p);
        }
      const ps = [...peers.values()].sort((a, b) => a.peer.localeCompare(b.peer));
      const total = ps.reduce((v, p) => v + (p.bytes || 0), 0);
      let wires = "",
        cards = "",
        stats = "",
        mini = "";
      ps.forEach((p, i) => {
        const host = esc(p.peer),
          name = esc(peerName(p.peer)),
          color = LanCharts.source(p.peer);
        const last = catalog?.health.find((h) => h.peer === p.peer);
        const pulse = pulses.get(p);
        const age = performance.now() - pulse;
        const moving = connected && age >= 0 && age < 1100;
        const label = moving ? "Đang truyền" : states[p.state],
          count = j && p.bytes != null ? (j.sources[p.peer] || 0) + " khối · " + size(p.bytes) : "";

        const shade =
          p.state === "FAILED"
            ? "#ff9082"
            : j?.state === "WAITING"
              ? "#ffc165"
              : moving
                ? i === 0
                  ? "#65b4ff"
                  : i === 1
                    ? "#bc96ff"
                    : color
                : p.state === "RESPONDED"
                  ? "#48e3ba"
                  : "#94a9c3";
        const y = ((i + 0.5) * 100) / ps.length;
        wires +=
          '<svg viewBox="0 0 100 100" preserveAspectRatio="none"><path d="M0 ' +
          y +
          " C50 " +
          y +
          ' 50 50 100 50" vector-effect="non-scaling-stroke" stroke="' +
          (j?.state === "WAITING" ? "#ffc165" : shade) +
          '" stroke-width="2.6" fill="none" ' +
          (moving
            ? 'class="line" data-sample="' + pulse + '" style="animation-delay:-' + Math.floor(age) + 'ms"'
            : p.state === "FAILED"
              ? 'stroke-dasharray="5 6"'
              : "") +
          "/></svg>";
        if (count) wires += '<b style="top:' + y + "%;color:" + shade + '">' + size(p.bytes) + "</b>";
        cards += `<div class="machine" title="${esc(p.peer)}"><span style="color:${shade}">${icon("server")}</span><div><b>${name}</b><small>${host}</small><small style="color:${shade}">${label}</small></div></div>`;
        const ratio = total ? (100 * (p.bytes || 0)) / total : 0;
        const bar = '<div class="track"><i style="background:' + color + ";width:" + ratio + '%"></i></div>';
        const pct = total && p.bytes != null ? ratio.toFixed(1).replace(".", ",") + "%" : "—";
        stats += `<div class="stat"><div class="row"><b><i class="dot" style="background:${color}"></i> &nbsp;${name}</b><strong>${pct}</strong></div><small>${esc(p.peer)}</small>${count ? bar + '<div class="row"><small>' + count + "</small><small>" + p.failures + " lỗi</small></div>" : ""}<p>${label}${last ? " · Lần tìm tệp: " + (last.online ? last.files + " tệp" : "lỗi") : ""}</p></div>`;
        if (count)
          mini += '<div class="row"><b>' + name + "</b><small>" + count + " · " + pct + "</small></div>" + bar;
      });
      const received = j ? size(j.received) + " / " + size(j.size) : "Node hiện tại";
      put(
        "#topology",
        `<div class="stage"><div>${cards || '<div class="empty">Chưa có nguồn</div>'}</div><div class="wires">${wires}</div><div class="machine receiver">${icon("screen")}<div><b>${nodeRole(s.port)}</b><small>${esc(location.origin)}</small><strong>${received}</strong></div></div></div>`,
      );

      text("#scope", s.transport.scheme.toUpperCase() + " / TCP · Trạng thái ứng dụng");
      text("#srcTitle", j ? "Đóng góp theo nguồn" : "Nguồn trong LAN");
      put("#sources", stats || '<p class="empty">Tìm qua UDP hoặc nhập địa chỉ để bắt đầu.</p>');
      put("#mini", mini);
      const responded = ps.filter(
        (p) => p.state === "RESPONDED" || (p.state === "REQUESTING" && p.processBytes > 0),
      ).length;
      const confirmed = catalog?.health.filter((p) => p.online).length;
      text(
        "#networkSummary",
        s.peers.length +
          " đã cấu hình · " +
          responded +
          " đã phản hồi · " +
          ps.filter((p) => p.state === "FAILED").length +
          " lỗi gần nhất. " +
          (j ? "Tỷ lệ theo byte tích lũy. " : "") +
          "Trạng thái yêu cầu trong lần chạy này.",
      );
      const sum = (k) => s.jobs.reduce((n, x) => n + x[k], 0);
      const values = [
        ["network", confirmed == null ? "Đã phản hồi" : "Nguồn lần tìm gần nhất", confirmed ?? responded],
        ["file", "Tệp tìm thấy", catalog?.files.length ?? "—"],
        ["speed", "Tổng tốc độ TB", size(sum("bytesPerSecond")) + "/s"],
        ["save", "Đã nhận hợp lệ", size(sum("received"))],
        ["done", "Đã hoàn thành", s.jobs.filter((x) => x.state === "COMPLETED").length],
      ];
      put(
        "#metrics",
        values
          .map(
            ([i, l, v], k) =>
              '<section><div class="icon" style="color:' +
              ["var(--a)", "var(--b)", "var(--acc)", "var(--a)", "var(--acc)"][k] +
              '">' +
              icon(i) +
              "</div><div><small>" +
              l +
              "</small><strong>" +
              v +
              "</strong></div></section>",
          )
          .join(""),
      );
      return ps;
    }
    // Một ô có thể gộp nhiều khối. Không suy diễn nguồn cho khối phục hồi.
    function chunks(j, ps) {
      const keys = new Map();
      const bins = j.chunkBins
        .map((b) => {
          const i = ps.findIndex((p) => p.peer === b.requestSources[0]);
          let [color, label] = b.active
            ? ["#eab308", "Đang yêu cầu"]
            : b.failed
              ? ["#f05252", "Lỗi"]
              : b.restored === b.total
                ? ["#14b8a6", "Khôi phục"]
                : !b.verified
                  ? ["var(--line)", "Còn thiếu"]
                  : b.verified !== b.total || b.restored || b.requestSources.length !== 1 || i < 0
                    ? ["#7995ab", "Gộp / chưa rõ"]
                    : [LanCharts.source(ps[i].peer), peerName(ps[i].peer)];
          keys.set(color, label);
          const tip = esc(
            "Khối " +
              b.from +
              (b.from === b.to ? "" : "–" + b.to) +
              " · " +
              label +
              " · Hợp lệ " +
              b.verified +
              "/" +
              b.total +
              " · Yêu cầu " +
              b.active +
              " · Lỗi " +
              b.failed +
              " · Khôi phục " +
              b.restored +
              " · " +
              b.requestSources.join(", "),
          );
          return (
            '<i tabindex="0" aria-label="' + tip + '" title="' + tip + '" style="background:' + color + '"></i>'
          );
        })
        .join("");
      return (
        '<div class="grid">' +
        bins +
        '</div><div class="legend">' +
        [...keys].map(([c, l]) => '<span><i style="background:' + c + '"></i>' + esc(l) + "</span>").join("") +
        "</div>"
      );
    }
    function speed(j) {
      const seq = samples.get(j.id) || [],
        max = Math.max(1, ...seq.map((p) => p.v)),
        now = performance.now();
      const pts = seq.map((p) => [300 - (now - p.t) / 200, 58 - (54 * p.v) / max].join(",")).join(" ");
      put(
        "#chart",
        '<p>Trung bình phiên · 60 giây gần nhất</p><svg viewBox="0 0 300 62" preserveAspectRatio="none"><path d="M0 4H300M0 31H300M0 58H300" stroke="var(--line)"/><polyline points="' +
          pts +
          '" stroke="var(--a)" stroke-width="2.5" fill="none"/></svg><div class="row"><b>' +
          size(j.state==="DOWNLOADING" ? j.bytesPerSecond : 0) +
          "/s</b><small>Đỉnh " +
          size(Math.max(0, ...seq.map((p) => p.v))) +
          "/s</small></div>",
      );
    }

    function job(j, ps) {
      const done = j.state === "COMPLETED",
        pct = done ? 100 : j.size ? Math.floor((j.received / j.size) * 100) : 0;
      const restored = j.chunkBins.reduce((n, b) => n + b.restored, 0);
      // PAUSED cũng xảy ra khi người dùng bấm dừng. Chỉ gọi là phục hồi khi có khối từ đĩa và nhật ký mở phiên.
      const recovery = j.state === "PAUSED" && !j.running && restored > 0 &&
        j.recoveryCount > 0 && j.events[0]?.includes("[RECOVERY]") && j.message === "Sẵn sàng tiếp tục";
      const waiting = j.state === "WAITING";
      const tone = recovery ? "recovered" : waiting ? "wait" : done ? "success" : "";
      const banner = recovery
        ? '<strong>Đã phục hồi ' + restored + '/' + j.chunks + ' khối từ ổ đĩa</strong>Còn thiếu ' + (j.chunks - j.completedChunks) + ' khối. Nhấn Tiếp tục khi nguồn sẵn sàng.'
        : waiting
          ? '<strong>Đang chờ nguồn kết nối trở lại</strong>Đã giữ ' + j.completedChunks + '/' + j.chunks + ' khối. Ứng dụng tự thử lại.'
          : done
            ? '<strong>' + icon("done") + ' Hoàn tất · SHA-256 hợp lệ</strong><div class="hash">' + esc(j.id) + '</div>'
            : esc(j.message);
      text("#badge", recovery ? "RECOVERY · PAUSED" : j.state + " · " + (labels[j.state] || "Chưa rõ"));
      $("#badge").className =
        "tag " +
        (tone || (["PAUSED", "WAITING"].includes(j.state) ? "warn" : ["ERROR", "CANCELLED"].includes(j.state) ? "bad" : ""));
      const opened = $("#jobs details[open]"),
        focus = $("#jobs .grid i:focus");
      const idx = focus ? [...focus.parentElement.children].indexOf(focus) : -1;
      put(
        "#jobs",
        `<article class="job" data-state="${esc(j.state)}"><div class="row file"><div class="icon">${icon("file")}</div><div class="grow"><h3>${esc(j.name)}</h3><p>${size(j.received)} / ${size(j.size)} · ${size(j.state==="DOWNLOADING" ? j.bytesPerSecond : 0)}/s TB phiên · ${Math.floor((j.activeMillis||0)/1000)} s hoạt động${j.etaSeconds>=0&&j.running?" · còn khoảng "+j.etaSeconds+" s":""}</p></div><div class="big">${esc(progressLabel(j,Number(pct)))}</div></div>
 <div class="track" role="progressbar" aria-label="Tiến độ" aria-valuenow="${pct}"><i style="width:${pct}%"></i></div>
 <div class="row"><small>${j.completedChunks} / ${j.chunks} khối đã xác minh</small><small>${done ? "SHA-256 hợp lệ" : "Thiếu " + (j.chunks - j.completedChunks) + " khối"} · ${(j.activeMillis / 1000).toFixed(1)} s</small></div>
 <div class="actions">${j.state === "COMPLETED" ? '<div class="details">Lưu tại: ' + esc(j.output) + '</div><div class="actions"><button class="secondary" data-job="' + j.id + '" data-action="cleanup" title="Giữ tệp hoàn tất, chỉ xóa các khối tạm">Dọn khối tạm</button></div>' : `<div class="actions">${["CANCELLED", "CANCELLING"].includes(j.state) ? "" : `<button class="secondary" data-job="${j.id}" data-action="${j.running ? "pause" : "resume"}">${j.running ? "Tạm dừng" : "Tiếp tục"}</button>`}</div>`}${jobActions(j)}${j.canProvideChunks ? `<div class="actions">${sharingButton(j.id, j.sharingEnabled)}</div>` : ""}</div>
 <div class="row" style="margin-top:15px"><b>Bản đồ khối</b><small>${j.completedChunks - restored} từ mạng · ${restored} từ đĩa</small></div>
 ${chunks(j, ps)}
 <div class="telemetry"><span>Retry <b>${j.retryRequests}</b></span><span>Failover <b>${j.failoverAttempts}</b></span><span>${esc(j.scheduler)}</span></div>
 <div class="info ${tone}">${banner}</div>
 <details class="advanced"><summary>Thống kê, nhật ký và phục hồi</summary>
 <p>${esc(j.scheduler)} · ${j.knownAvailabilitySources} nguồn có thông tin khối · TB tích lũy ${size(j.averageBytesPerSecond)}/s</p>
 <p>Tích lũy · ${j.failedRequests} lỗi · ${j.retryRequests} thử lại · ${j.failoverAttempts} thử nguồn kế · ${esc(j.historyCoverage)}</p>
 <p>Tiến trình này · ${j.processRetryRequests} thử lại · ${j.processFailoverAttempts} thử nguồn kế. Khối khôi phục không gán lại nguồn.</p>
 <pre>${esc(j.events.join("\n"))}</pre><div class="hash">SHA-256 ${esc(j.id)}</div></details></article>`,
      );
      if (opened && opened.dataset.job === j.id) $("#jobs details").open = true;
      $("#jobs details").dataset.job = j.id;
      if (idx >= 0) $("#jobs .grid").children[idx]?.focus({ preventScroll: true });
      speed(j);
    }
    function logs() {
      if (frozen || !latestStatus) return;
      const s = latestStatus,
        q = $("#eventFilter").value.toLowerCase();
      const events = [...s.network.events, ...s.jobs.flatMap((j) => j.events.map((e) => j.name + " " + e))];
      const kinds = [
        ...new Set(
          events.flatMap(
            (v) => v.match(/\b(?:UDP|HTTP|REQUEST|RECOVERY|WAITING|RETRY|ERROR|COMPLETED|FAILOVER)\b/g) || [],
          ),
        ),
      ].sort();
      const k = $("#kind").value;
      put(
        "#kind",
        '<option value="">Tất cả sự kiện</option>' + kinds.map((t) => "<option>" + t + "</option>").join(""),
      );
      $("#kind").value = kinds.includes(k) ? k : "";
      const stamp = (v) => Date.parse(v.match(/\d{4}-\d{2}-\d{2}T[^ ]+/)?.[0] || "") || 0;
      const box = $("#activityLog"),
        top = box.scrollTop;
      const lines = events
          .filter((v) => v.includes($("#kind").value) && v.toLowerCase().includes(q))
          .sort((a, b) => stamp(b) - stamp(a))
          ;
      // Nội dung sao chép vẫn là các dòng gốc, không chèn nhãn giả vào dữ liệu.
      const colored = lines.map(line => {
        const event = line.replace(/^.*?\d{4}-\d\d-\d\dT\S+\s+/, "");
        const kind = event.match(/^\[(UDP|HTTP|REQUEST|WAITING|RETRY|FAILOVER|RECOVERY|ERROR|COMPLETED)\]/)?.[1]
          || (event.startsWith("Hoàn tất. SHA-256") ? "COMPLETED" : event.includes(" lỗi (") ? "ERROR" : "");
        return '<span class="'+kind+'">'+esc(line)+'</span>';
      });
      put("#activityLog",colored.join("\n") || "Chưa có sự kiện phù hợp.");
      box.scrollTop = $("#auto").checked ? 0 : top;
    }
    $("#kind").onchange = $("#eventFilter").oninput = logs;
    $("#freeze").onclick = () => {
      frozen = !frozen;
      text("#freeze", frozen ? "Tiếp tục hiển thị" : "Dừng hiển thị");
      logs();
    };
    $("#copyLog").onclick = () => clip($("#activityLog").textContent);
    function paint(s) {
      if (!s) return;
      const j = s.jobs.find((x) => x.id === chosen) || s.jobs.find((x) => x.running) || s.jobs[0];
      chosen = j?.id || "";
      put(
        "#pick",
        s.jobs
          .map(
            (x) =>
              '<option value="' +
              esc(x.id) +
              '">' +
              esc(x.name) +
              " · " +
              esc(x.id.slice(0, 8)) +
              " · " +
              esc(labels[x.state] || x.state) +
              "</option>",
          )
          .join(""),
      );
      $("#pick").value = chosen;
      $("#pick").hidden = s.jobs.length < 2;
      $(".left").classList.toggle("filesFirst", !demo() && (page === 1 || page === 2 || (!j && !!catalog)));
      const ps = network(s, j);
      $("#speedPanel").hidden = !j || page > 1;
      $("#quick").hidden = page !== 2 && (page !== 0 || !!j);
      $("#badge").hidden = !j;
      if (j) job(j, ps);
      else put("#jobs", '<p class="muted">Chưa có phiên. Tìm tệp từ nguồn đã lưu rồi chọn Tải tệp.</p>');
      put(
        "#config",
        [
          ["Chọn khối", s.settings.scheduler === "adaptive" ? "Adaptive" : s.settings.scheduler === "rarest-first" ? "Rarest-first" : "Round-robin"],
          [
            "Giới hạn tổng",
            s.settings.downloadLimitKiB ? s.settings.downloadLimitKiB + " KiB/s" : "Không giới hạn",
          ],
          ["Xác minh", "SHA-256"],
        ]
          .map(([l, v]) => '<div class="row"><small>' + l + "</small><b>" + v + "</b></div>")
          .join("") + '<button data-go="5">Điều chỉnh tải</button>',
      );
      put(
        "#projectionSpeed",
        demo() && j ? $("#chart").innerHTML + '<div class="recent">' + esc(j.events[0] || "") + "</div>" : "",
      );
      if (page === 4) logs();
    }
    async function refresh(incoming) {
      if (polling) {
        refresh.pending = true;
        return;
      }
      polling = true;
      try {
        const s = incoming && Array.isArray(incoming.jobs) ? incoming : await api("status");
        if (!connected) notice("");
        observeTransfers(s, connected ? latestStatus : null);
        connected = true;
        latestStatus = s;
        // Lưu mẫu tốc độ trung bình API đã trả về, không gửi yêu cầu đo riêng.
        const now = performance.now();
        for (const id of samples.keys()) if (!s.jobs.some((j) => j.id === id)) samples.delete(id);
        for (const j of s.jobs)
          samples.set(
            j.id,
            [...(samples.get(j.id) || []), { t: now, v: j.bytesPerSecond }].filter((p) => now - p.t <= 60000),
          );
        text(
          "#networkAddress",
          "Bind " +
            s.network.bind +
            " · IPv4 " +
            s.network.ipv4.join(", ") +
            " · TLS " +
            (s.transport.scheme === "https" ? "bật" : "tắt") +
            " · mTLS " +
            (s.transport.mutualTls ? "bật" : "tắt"),
        );
        identifyNode(s.port);
        window.LanSidebar?.identity(window.LanDashboard?.state()?.name || nodeRole(s.port), location.host, true);
        $("#swarmInfo").textContent =
          s.jobs.filter((j) => j.availableForPeers).length +
          " phiên có thể chia sẻ · " +
          s.jobs.reduce((n, j) => n + (j.uploadedChunks || 0), 0) +
          " khối đã phục vụ cho node khác. UDP: " +
          (s.discovery === "UDP discovery ready" ? "sẵn sàng" : "không sẵn sàng");
        $("#transportInfo").textContent =
          s.transport?.scheme === "https"
            ? s.transport.mutualTls
              ? "HTTPS/TLS đang bật. Chỉ chấp nhận kết nối có chứng thư khách được tin cậy."
              : "HTTPS/TLS đang bật. Chứng thư nguồn được kiểm tra; chưa bắt buộc chứng thư khách."
            : "HTTP đang bật. Dùng trên LAN tin cậy hoặc khởi động với cấu hình HTTPS.";
        const sharedCount = new Set([
          ...s.shared.filter((f) => f.sharingEnabled && f.availableForPeers !== false).map((f) => f.id),
          ...s.jobs.filter((j) => j.availableForPeers).map((j) => j.id),
        ]).size;
        text("#sharingCount", sharedCount + " tệp đang chia sẻ");
        $("#root").textContent = s.root;
        if (initial) {
          $("#peers").value = s.peers.join("\n");
          $("#scheduler").value = s.settings.scheduler;
          $("#downloadLimit").value = s.settings.downloadLimitKiB;
          initial = false;
        }
        put(
          "#shared",
          s.shared
            .map(
              (f) =>
                `<div class="file"><h3>${fileGlyph(f.name)} ${esc(f.name)}</h3><div class="details">${size(f.size)} · ${f.chunks} khối</div><details><summary>SHA-256 · ${esc(f.id.slice(0,12))}…</summary><div class="hash">${esc(f.id)}</div><button data-copy="${esc(f.id)}">Sao chép SHA-256</button></details><div class="details">${f.sharingEnabled ? (f.availableForPeers === false ? "Tệp không còn khả dụng" : "Đang chia sẻ") : "Đã ngừng chia sẻ"}</div><div class="actions">${sharingButton(f.id, f.sharingEnabled)}</div></div>`,
            )
            .join(""),
        );

        filterShares();
        paint(s);
      } catch (e) {
        if (!(e instanceof TypeError && /fetch/i.test(e.message))) console.error(e);
        connected = false;
        window.LanSidebar?.connection(false);
        text("#online", "Mất kết nối");
        notice(
          "Không thể cập nhật. Dữ liệu cũ có thể đã thay đổi. Sau khi khởi động lại node, hãy tải lại trang.",
          true,
        );
      } finally {
        polling = false;
        if (refresh.pending) {
          refresh.pending = false;
          refresh();
        }
      }
    }
    mode();
    go(0);
    refresh();
    setInterval(()=>{if(window.LanLive?.healthy){
      if(page===3||page===4||page===1&&window.LanDashboard?.state()?.jobsTruncated)refresh();
      if(page===7&&window.LanDashboard?.state()?.queue?.total>64)action(null,loadQueue);
    }}, 5000);

    let historyPageNumber=1,historyTotal=0;
    const timeText=x=>x?new Date(x).toLocaleString("vi-VN"):"Chưa có";
    function fileKind(name){
      const ext=name.split(".").pop().toLowerCase();
      const kinds={doc:"Word",docx:"Word",xls:"Excel",xlsx:"Excel",ppt:"PowerPoint",pptx:"PowerPoint",png:"Ảnh",jpg:"Ảnh",jpeg:"Ảnh",webp:"Ảnh",gif:"Ảnh",mp4:"MP4",mkv:"Video",mov:"Video",avi:"Video",mp3:"MP3",wav:"Audio",pdf:"PDF",zip:"ZIP",rar:"RAR","7z":"7Z",txt:"TXT",bin:"BIN"};
      return Object.hasOwn(kinds,ext)?kinds[ext]:"Tệp";
    }
    async function enqueueFile(id,name){
      const form={id};if(name)form.name=name;
      try{const r=await api("queue/add",form);if(r.duplicate)notice("Nội dung đã có; không tạo phiên trùng.");return r;}
      catch(err){
        if(!String(err.message).includes("đã tồn tại"))throw err;
        const next=prompt("Tệp đích đã tồn tại. Nhập tên khác, hoặc Hủy để bỏ qua:",name||"");
        if(!next)return;
        try{return await api("queue/add",{id,name:next,conflict:"rename"});}
        catch(again){if(!String(again.message).includes("đã tồn tại")||!confirm("Thay thế tệp "+next+"? Chỉ xác nhận khi bạn muốn ghi đè."))throw again;return await api("queue/add",{id,name:next,conflict:"replace",confirm:true});}
      }
    }
    function progressLabel(j,percent){if(j.state==="COMPLETED")return "100%";if(j.state==="FAILED"||j.state==="ERROR")return "Thất bại";if(percent>=100)return j.pipeline?.phase==="SAVING"?"Chưa lưu xong":"Đang xác minh";return percent.toFixed(1)+"%";}
    function fileGlyph(name){
      const k=fileKind(name);
      const tag=({Word:"DOC",Excel:"XLS",PowerPoint:"PPT",Ảnh:"IMG",Video:"VID",Audio:"AUD"})[k]||k;
      return '<svg viewBox="0 0 32 32" width="32" height="32" fill="none" stroke="currentColor" aria-hidden="true"><path stroke-width="1.6" d="M5 2h14l8 8v20H5zM19 2v9h8"/><text x="16" y="23" text-anchor="middle" font-size="9" font-weight="bold" fill="currentColor" stroke="none">'+tag+'</text></svg>';
    }
    function compactQueue(){document.querySelectorAll("#queueItems .queueCard > .queueTools").forEach(tools=>{if(tools.querySelector(".queueMore"))return;const other=[...tools.children].slice(1);if(!other.length)return;const details=document.createElement("details");details.className="queueMore";const summary=document.createElement("summary");summary.textContent="Thao tác khác / tùy chọn";details.append(summary);const group=document.createElement("div");group.className="queueTools";other.forEach(x=>group.append(x));details.append(group);tools.append(details);});}
    async function loadQueue(incoming){
      const q=incoming || await api("queue");text("#queueDbError",q.databaseError||"");
      if(document.activeElement!==$("#queueConcurrency"))$("#queueConcurrency").value=q.maxConcurrent;
      put("#queueMetrics",[["Tổng tệp",q.total],["Đang tải",q.active],["Chờ / tạm dừng",q.pending],["Hoàn tất",q.completed],["Tổng tốc độ",size(q.bytesPerSecond)+"/s"],["Còn lại",size(q.remainingBytes)]].map(([k,v])=>"<div><small>"+esc(k)+"</small><b>"+esc(v)+"</b></div>").join(""));
      if($("#queueItems").contains(document.activeElement))return;
      put("#queueItems",q.items.map(j=>{
        const percent=j.size?Math.min(100,100*j.received/j.size):(j.state==="COMPLETED"?100:0);
        const paused=["PAUSED","RECOVERY","FAILED"].includes(j.state),terminal=["COMPLETED","CANCELLED"].includes(j.state);
        return '<article class="queueCard" data-state="'+esc(j.state)+'"><div class="row"><div class="grow"><small>'+fileKind(j.name)+'</small><h3><span class="fileGlyph">'+fileGlyph(j.name)+'</span>'+esc(j.name)+'</h3><small>'+size(j.received)+' / '+size(j.size)+' · '+j.completedChunks+'/'+j.chunks+' khối · '+Object.keys(j.sources).length+' nguồn</small></div><span class="tag">'+esc(labels[j.state]||j.state)+'</span><b class="fileProgressLabel">'+esc(progressLabel(j,percent))+'</b></div><div class="queueProgress"><span style="width:'+percent+'%"></span></div><small>Khối đã nhận: '+percent.toFixed(1)+'% · '+size(j.state==="DOWNLOADING" ? j.bytesPerSecond : 0)+'/s · '+(j.etaSeconds>=0?'Ước tính '+j.etaSeconds+' giây':'Chưa đủ dữ liệu ước tính')+' · '+esc(j.message)+'</small><div class="queueTools" data-id="'+esc(j.id)+'">'+
          (!terminal?'<button data-qact="'+(paused?'resume':'pause')+'">'+(paused?'Tiếp tục / thử lại':'Tạm dừng')+'</button><button data-qact="cancel">Hủy</button><button data-qact="top">Đưa lên đầu</button>':'<button data-qact="clear">Bỏ khỏi danh sách</button>')+
          '<label>Ưu tiên <select data-qfield="priority"><option value="0" '+(j.priority===0?'selected':'')+'>Cao</option><option value="1" '+(j.priority===1?'selected':'')+'>Bình thường</option><option value="2" '+(j.priority===2?'selected':'')+'>Thấp</option></select></label><label>Tác vụ lấy khối <select data-qfield="workers">'+[1,2,3,4].map(x=>'<option '+(x===j.workers?'selected':'')+'>'+x+'</option>').join('')+'</select></label><label>Giới hạn KiB/s <input type="number" min="0" max="1048576" data-qfield="limitKiB" value="'+j.limitKiB+'"></label><button data-qact="configure">Lưu</button></div></article>';
      }).join("")||'<div class="empty">Chưa có tệp. Tìm nguồn hợp lệ và chọn một hoặc nhiều tệp để tải.</div>');
      compactQueue();
    }
    function historyQuery(){const q=new URLSearchParams({page:historyPageNumber,limit:10,name:$("#historyName").value,state:$("#historyState").value,device:$("#historyDevice").value,sort:$("#historySort").value});if($("#historyFrom").value)q.set("from",new Date($("#historyFrom").value+"T00:00:00").getTime());if($("#historyTo").value)q.set("to",new Date($("#historyTo").value+"T23:59:59.999").getTime());return q;}
    async function loadHistory(){
      const h=await api("history?"+historyQuery());historyTotal=h.total;
      text("#historyCount","Trang "+h.page+" · "+h.total+" phiên");$("#historyPrev").disabled=h.page<=1;$("#historyNext").disabled=h.page*10>=h.total;
      put("#historyItems",h.items.map(j=>'<article class="queueCard" data-state="'+esc(j.state)+'"><div class="row"><div class="grow"><small>'+fileKind(j.name)+'</small><h3><span class="fileGlyph">'+fileGlyph(j.name)+'</span>'+esc(j.name)+'</h3><small>'+size(j.size)+' · '+esc(labels[j.state]||j.state)+' · '+j.sourceCount+' nguồn · SHA-256: '+(j.sha256Valid?'Đã xác minh':'Chưa hoàn tất')+'</small></div><b>'+size(j.averageBytesPerSecond)+'/s TB tiến độ</b></div><p class="details">Bắt đầu: '+esc(timeText(j.startedAt))+' · Kết thúc: '+esc(timeText(j.completedAt))+' · Hoạt động: '+(j.activeMillis/1000).toFixed(1)+' s<br>Retry '+j.retryRequests+' · Failover '+j.failoverAttempts+' · Phục hồi '+j.recoveredChunks+' khối</p><div class="actions" data-id="'+esc(j.id)+'"><button data-hact="detail">Chi tiết / nguồn</button><button data-hact="redownload">Tải lại / kiểm tra</button>'+(j.state==="COMPLETED"?'<button data-hact="open">Mở thư mục</button>':'')+'<button data-hact="delete">Ẩn lịch sử</button></div></article>').join("")||'<div class="empty">Không có lịch sử phù hợp bộ lọc.</div>');
    }
    $("#queueConcurrency").onchange=e=>action(e.target,async()=>{await api("queue/settings",{maxConcurrent:e.target.value});await loadQueue();});
    $("#historyFilter").onsubmit=e=>{e.preventDefault();historyPageNumber=1;action(null,loadHistory);};
    $("#historyPrev").onclick=()=>{historyPageNumber--;action(null,loadHistory);};$("#historyNext").onclick=()=>{historyPageNumber++;action(null,loadHistory);};
    $("#closeHistoryDetail").onclick=()=>$("#historyDialog").close();
    for(const [selector,format] of [["#exportHistoryCsv","csv"],["#exportHistoryJson","json"]])$(selector).onclick=e=>action(e.target,async()=>{
      const response=await fetch("/api/history/export?"+historyQuery()+"&format="+format,{headers:{"X-Lan-Token":TOKEN}});
      if(!response.ok)throw Error(await response.text());const href=URL.createObjectURL(await response.blob()),a=document.createElement("a");a.href=href;a.download="LAN-Transfer-history."+format;a.click();setTimeout(()=>URL.revokeObjectURL(href),1000);
    });
    document.addEventListener("click",e=>{
      if(e.target.closest("#selectAllFiles,#unmark")){
        const on=!!e.target.closest("#selectAllFiles");
        document.querySelectorAll("#catalog article:not([hidden]) [data-enqueue-select]").forEach(x=>{
          x.checked=on;x.dispatchEvent(new Event("change",{bubbles:true}));
        });
      }
      if(e.target.closest("#enqueueSelected"))action(e.target,async()=>{const selected=[...document.querySelectorAll("#catalog article:not([hidden]) [data-enqueue-select]:checked")];if(!selected.length)throw Error("Chọn ít nhất một tệp.");for(const x of selected)await enqueueFile(x.dataset.enqueueSelect);go(7);await loadQueue();});
      const save=e.target.closest("[data-saveas]");if(save)action(save,async()=>{const name=prompt("Tên tệp trong thư mục downloads (không nhập đường dẫn):");if(name){await enqueueFile(save.dataset.saveas,name);go(7);}});
      const bulk=e.target.closest("[data-queue-bulk]");
      if(bulk)action(bulk,async()=>{await api("queue/bulk",{action:bulk.dataset.queueBulk});await loadQueue();});
      const b=e.target.closest("[data-qact]");
      if(b)action(b,async()=>{if(b.dataset.qact==="cancel"&&!confirm("Hủy tệp này và giữ các khối đã xác minh?"))return;const parent=b.closest("[data-id]"),f={id:parent.dataset.id,action:b.dataset.qact};parent.querySelectorAll("[data-qfield]").forEach(x=>f[x.dataset.qfield]=x.value);await api("queue/action",f);b.blur();await loadQueue();await refresh();});
      const h=e.target.closest("[data-hact]");
      if(h)action(h,async()=>{const id=h.closest("[data-id]").dataset.id,op=h.dataset.hact;if(op==="detail"){const d=await api("history/detail?id="+encodeURIComponent(id));renderHistoryDetail(d);text("#historyDetail",JSON.stringify(d,null,2));$("#historyDialog").showModal();}else{if(op==="delete"&&!confirm("Ẩn bản ghi? Tệp và checkpoint được giữ nguyên."))return;await api("history/"+op,{id});await loadHistory();}});
    });
    // Queue/performance update from snapshots; history refreshes on completion/navigation.

    const noData="Chưa có dữ liệu",perfPoints=[];
    function measured(v,unit=""){return typeof v==="number"&&Number.isFinite(v)?v.toFixed(1)+unit:noData;}
    function bars(rows,key,label){const max=Math.max(1,...rows.map(r=>Number(r[key])||0));return rows.map(r=>'<div class="perfBar"><span>'+esc(r.peer||r.label)+'</span><div class="track"><i style="width:'+Math.max(0,100*(Number(r[key])||0)/max)+'%"></i></div><b>'+esc(label(r[key]))+'</b></div>').join("")||'<p>'+noData+'</p>';}
    function renderHistoryDetail(d){
      const j=d.session||{},p=d.performance||{},avg=j.activeMillis&&Array.isArray(p.sources)?p.sources.reduce((sum,r)=>sum+(r.validBytes||0),0)*1000/j.activeMillis:null;
      const fields=[["Tệp",j.name||noData],["Loại",j.name?fileKind(j.name):noData],["Dung lượng",j.size==null?noData:size(j.size)],["Trạng thái",labels[j.state]||j.state||noData],["Bắt đầu",j.startedAt?timeText(j.startedAt):noData],["Kết thúc",j.completedAt?timeText(j.completedAt):noData],["Hoạt động",j.activeMillis==null?noData:(j.activeMillis/1000).toFixed(2)+" s"],["Goodput đã ghi nhận TB",avg==null?noData:size(avg)+"/s"],["Đỉnh payload (cửa sổ 1s)",p.peakBytesPerSecond==null?noData:size(p.peakBytesPerSecond)+"/s"],["Thuật toán đã dùng",p.algorithms?.length?p.algorithms.join(", "):noData],["Retry / Failover",j.retryRequests==null?noData:j.retryRequests+" / "+j.failoverAttempts],["Khối phục hồi",j.recoveredChunks??noData],["SHA-256",j.sha256Valid?"Đầu ra đã xác minh":"Chưa có đầu ra được xác minh"]];
      const sources=d.sources||[],timeline=[...(p.decisions||[]),...(d.events||[])].sort((a,b)=>(b.time||0)-(a.time||0)).slice(0,128);
      put("#historyStructured",'<div class="historyFields">'+fields.map(([k,v])=>'<div><small>'+esc(k)+'</small><strong>'+esc(v)+'</strong></div>').join("")+'</div><h3>Nguồn đã quan sát</h3>'+sources.map(x=>'<article class="queueCard"><b>'+esc(x.endpoint)+'</b><p>'+x.blocks+' khối · '+size(x.bytes)+' · '+x.failures+' lỗi</p></article>').join("")+(sources.length?'':'<p>'+noData+'</p>')+'<h3>Dòng thời gian sự kiện</h3><div class="perfTimeline">'+timeline.map(x=>'<article><b>'+esc(x.kind||"EVENT")+'</b> · '+esc(x.time?timeText(x.time):noData)+'<br>'+esc(x.detail||x.reason||"")+(x.source?'<br>'+esc(x.source)+' · khối '+esc(x.chunk):'')+'</article>').join("")+'</div>');
    }
    async function loadPerformance(incoming){
      const data=incoming || await api("performance"),jobs=data.jobs,rows=new Map();let network=0,good=0,active=0,retry=0,failover=0,success=0,failure=0;
      text("#perfAlgorithm",data.algorithm);
      for(const j of jobs){const p=j.performance||{};network+=p.throughput||0;good+=p.goodput||0;retry+=j.processRetryRequests||0;failover+=j.processFailoverAttempts||0;
        for(const r of p.sources||[]){const old=rows.get(r.peer);if(!old)rows.set(r.peer,{...r});else{for(const k of ["assigned","successfulRequests","failedRequests","validBytes","validChunks","networkBytes","activeTasks"])old[k]=(old[k]||0)+(r[k]||0);if(r.lastResponseAt>old.lastResponseAt){old.responseMs=r.responseMs;if(r.ewmaBytesPerSecond!=null)old.ewmaBytesPerSecond=r.ewmaBytesPerSecond;old.lastResponseAt=r.lastResponseAt;}if(old.ewmaBytesPerSecond==null&&r.ewmaBytesPerSecond!=null)old.ewmaBytesPerSecond=r.ewmaBytesPerSecond;old.adaptiveScore=r.adaptiveScore;old.state=r.state;}}
      }
      const currentSources=new Map((data.sources||[]).map(r=>[r.peer,r]));for(const r of rows.values()){const live=currentSources.get(r.peer);if(live){r.activeTasks=live.activeTasks;r.state=live.state;r.adaptiveScore=live.score;if(live.ewmaBytesPerSecond!=null)r.ewmaBytesPerSecond=live.ewmaBytesPerSecond;r.responseMs=live.responseMs;}}
      const list=[...rows.values()],total=list.reduce((v,r)=>v+(r.validBytes||0),0);list.forEach(r=>{active+=r.activeTasks;success+=r.successfulRequests;failure+=r.failedRequests;r.share=total?100*r.validBytes/total:0;r.errorRate=r.successfulRequests+r.failedRequests?r.failedRequests/(r.successfulRequests+r.failedRequests):null;});
      put("#perfMetrics",[["Throughput payload",size(network)+"/s"],["Goodput",size(good)+"/s"],["Nguồn phản hồi / đang tải",list.filter(r=>r.state==="RESPONDED"||r.state==="ACTIVE").length],["Tác vụ đang chạy",active],["Thành công",success+failure?(100*success/(success+failure)).toFixed(1)+"%":noData],["Retry / Failover",retry+" / "+failover],["Ước tính còn lại",good>0&&jobs.some(j=>j.running)?Math.ceil(jobs.filter(j=>j.running).reduce((sum,j)=>sum+Math.max(0,j.size-j.received),0)/good)+" s (các phiên đang chạy)":noData]].map(([k,v])=>'<div><small>'+k+'</small><b>'+esc(v)+'</b></div>').join(""));
      put("#perfSources",list.map(r=>'<tr><td>'+esc(observedDeviceNames.get(r.peer)||'Chưa có tên quan sát')+'<small>'+esc(r.peer)+'</small></td><td>'+(r.ewmaBytesPerSecond==null?noData:size(r.ewmaBytesPerSecond)+"/s")+'</td><td>'+measured(r.responseMs," ms")+'</td><td>'+measured(r.errorRate==null?null:100*r.errorRate,"%")+'</td><td>'+r.validChunks+'</td><td>'+r.share.toFixed(1)+'%</td><td>'+(typeof r.adaptiveScore==='number'?r.adaptiveScore.toFixed(3):noData)+'</td><td>'+r.activeTasks+' / 2</td><td>'+esc(r.state)+'</td></tr>').join("")||'<tr><td colspan="9">'+noData+'</td></tr>');
      put("#perfContribution",bars(list,"validBytes",v=>size(v)));put("#perfErrorChart",bars(list,"errorRate",v=>v==null?noData:(v*100).toFixed(1)+"%"));
      perfPoints.push({t:Date.now(),n:network,g:good});if(perfPoints.length>60)perfPoints.shift();
      const max=Math.max(1,...perfPoints.flatMap(x=>[x.n,x.g])),line=k=>perfPoints.map((x,i)=>((x.t-perfPoints[0].t)*500/Math.max(1,perfPoints.at(-1).t-perfPoints[0].t)).toFixed(1)+","+(140-130*x[k]/max).toFixed(1)).join(" ");
      put("#perfSpeedChart",'<svg viewBox="0 0 510 150" role="img" aria-label="Throughput và goodput thực"><polyline fill="none" stroke="#508cf0" stroke-width="2" points="'+line("n")+'"/><polyline fill="none" stroke="#10b99e" stroke-width="2" points="'+line("g")+'"/></svg><small>Xanh dương: throughput · xanh ngọc: goodput · tối đa '+size(max)+'/s</small>');
      const decisions=jobs.flatMap(j=>j.performance?.decisions||[]).sort((a,b)=>b.time-a.time).slice(0,60);
      put("#perfDecisions",decisions.map(x=>'<article><b>'+esc(x.kind)+'</b> · '+esc(timeText(x.time))+' · khối '+esc(x.chunk)+'<br>'+esc(x.source)+'<br>'+esc(x.reason)+'</article>').join("")||'<p>'+noData+'</p>');
    }
    $("#benchmarkImport").onchange=async e=>{try{const file=e.target.files[0];if(!file)return;const d=JSON.parse(await file.text());if(!Array.isArray(d.summary))throw Error("Không có bảng summary thực nghiệm");text("#benchmarkContext",(d.scope||"Dữ liệu do người dùng nhập")+" · "+file.name);put("#benchmarkChart",bars(d.summary.map(r=>({label:r.scenario+" / "+r.algorithm,seconds:r.medianSeconds})),"seconds",v=>measured(v," s")));}catch(err){notice(err.message,true);}};
  