(function () {
  "use strict";

  var DEPTS = [
    ["directorate", "Project directorate"],
    ["technical", "Technical department"],
    ["world", "World department"],
    ["gameplay", "Gameplay department"],
    ["narrative", "Narrative department"],
    ["audio", "Audio department"],
    ["production", "Production department"],
    ["quality", "Quality department"]
  ];

  var seats = window.CCGS_ROSTER.map(function (row) {
    return {
      id: row.id,
      tier: row.tier,
      dept: row.dept,
      reportsTo: row.reportsTo,
      peer: row.peer,
      domain: row.domain,
      switchable: row.switchable,
      aiOn: row.aiOn,
      tasks: row.tasks.map(function (task, index) {
        var covered = row.switchable && !row.aiOn;
        return {
          id: row.id + "-" + task.id,
          title: task.title,
          detail: task.detail,
          executor: covered ? "algorithm" : "agent",
          status: covered ? "covered" : "queued",
          coverage: covered ? 100 : 0,
          order: index
        };
      })
    };
  });

  var byId = {};
  seats.forEach(function (seat) { byId[seat.id] = seat; });

  var state = {
    filter: "all",
    query: "",
    selected: null,
    pin: "5.7",
    log: [],
    flow: [],
    directives: {
      "creative-director": { rev: 1, text: "Vision, pillars and tone, with no new change." },
      "technical-director": { rev: 1, text: "UE 5.7/5.8 architecture and performance budgets, with no new change." },
      "producer": { rev: 1, text: "Plan, scope and risks, with no new change." }
    }
  };

  var originals = {};
  var PREF_KEY = "ccgs.studioGui.algorithmOn";

  var els = {};

  function stamp() {
    return new Date().toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", second: "2-digit" });
  }

  function toast(text) {
    var node = document.createElement("div");
    node.className = "toast";
    node.textContent = text;
    els.toasts.appendChild(node);
    window.setTimeout(function () { node.remove(); }, 4200);
  }

  function pushLog(text) {
    state.log.unshift({ at: stamp(), text: text });
    if (state.log.length > 80) state.log.pop();
    renderLog();
  }

  function label(id) {
    if (id === "user") return "user";
    return id;
  }

  function modeName(seat) {
    return seat.aiOn ? "AI agent" : "Multi-task algorithm";
  }

  function supervisorLine(seat) {
    var boss = byId[seat.reportsTo];
    if (!boss) return label(seat.reportsTo);
    if (boss.aiOn) return boss.id + " (Agent AI)";
    return boss.id + " (algorithm, 100% coverage)";
  }

  function counts() {
    var ai = seats.filter(function (s) { return s.aiOn; }).length;
    var algo = seats.length - ai;
    var busy = seats.filter(function (s) {
      return !s.aiOn || s.tasks.some(function (t) { return t.status === "active"; });
    }).length;
    return { ai: ai, algo: algo, busy: busy, total: seats.length };
  }

  function apex(id) {
    var seen = {};
    var current = id;
    var top = id;
    while (current && current !== "user" && !seen[current]) {
      seen[current] = true;
      top = current;
      if (byId[current] && byId[current].tier === 1) return current;
      current = byId[current] ? byId[current].reportsTo : null;
    }
    return top;
  }

  function snapshot(seat) {
    originals[seat.id] = seat.tasks.map(function (task) {
      return {
        id: task.id,
        title: task.title,
        detail: task.detail,
        executor: "agent",
        status: "queued",
        coverage: 0,
        order: task.order
      };
    });
  }

  function bindAlgorithm(seat) {
    var spec = window.CCGS_ALGORITHMS[seat.id];
    var director = apex(seat.id);
    var directive = state.directives[director];
    seat.boundFrom = director;
    seat.boundRev = directive.rev;
    var extra = schemaDuties(seat.id);
    var steps = spec.steps.concat(extra);
    seat.tasks = steps.map(function (step, index) {
      return {
        id: seat.id + "-" + step.id + "-" + directive.rev,
        title: step.title,
        detail: step.detail + " Directive " + director + " #" + directive.rev + ": " + directive.text,
        executor: "algorithm",
        status: "covered",
        coverage: 100,
        order: index
      };
    });
  }

  function schemaDuties(id) {
    var pipe = window.CCGS_PIPELINE;
    if (!pipe) return [];
    var duties = [];
    pipe.steps.forEach(function (step) {
      if (!step.algorithms || step.algorithms.indexOf(id) === -1) return;
      duties.push({
        id: "schema-" + step.n,
        title: "Schema, step " + step.n + ": " + step.title,
        detail: step.rule + " Scope: " + step.items.join("; ") + "."
      });
    });
    if (pipe.limits && pipe.limits[id]) {
      duties.push({
        id: "schema-limit",
        title: "Schema limit",
        detail: pipe.limits[id]
      });
    }
    return duties;
  }

  function restoreAgent(seat) {
    seat.tasks = originals[seat.id].map(function (task) {
      return {
        id: task.id,
        title: task.title,
        detail: task.detail,
        executor: "agent",
        status: "queued",
        coverage: 0,
        order: task.order
      };
    });
    seat.boundFrom = "";
    seat.boundRev = 0;
  }

  function rebindFrom(directorId) {
    var ids = [];
    seats.forEach(function (seat) {
      if (!seat.switchable || seat.aiOn) return;
      if (apex(seat.id) !== directorId) return;
      bindAlgorithm(seat);
      ids.push(seat.id);
    });
    return ids;
  }

  function loadAlgoPrefs() {
    try {
      var raw = window.localStorage.getItem(PREF_KEY);
      return raw ? JSON.parse(raw) : {};
    } catch (err) {
      return {};
    }
  }

  function saveAlgoPrefs() {
    var map = {};
    seats.forEach(function (seat) {
      if (seat.switchable) map[seat.id] = !seat.aiOn;
    });
    try {
      window.localStorage.setItem(PREF_KEY, JSON.stringify(map));
    } catch (err) { /* private mode: choice lasts this page only */ }
  }

  function installAlgorithms() {
    var saved = loadAlgoPrefs();
    seats.forEach(snapshot);
    seats.forEach(function (seat) {
      if (!window.CCGS_ALGORITHMS[seat.id]) return;
      seat.switchable = true;
      var algorithmOn = saved[seat.id] === true;
      seat.aiOn = !algorithmOn;
      if (algorithmOn) bindAlgorithm(seat);
      else restoreAgent(seat);
    });
  }

  function setSeat(id, aiOn, silent) {
    var seat = byId[id];
    if (!seat || !seat.switchable || seat.aiOn === aiOn) return false;
    seat.aiOn = aiOn;
    if (aiOn) restoreAgent(seat);
    else bindAlgorithm(seat);
    saveAlgoPrefs();
    if (!silent) {
      if (aiOn) {
        pushLog(seat.id + " ON: CCGS directorate AI agent. Algorithm idle. Supervisor: " + supervisorLine(seat) + ".");
        toast(seat.id + ": ON — directorate AI agent.");
      } else {
        pushLog(seat.id + " OFF: multi-task algorithm. AI agent unused. Coverage 100% under " + seat.boundFrom + " #" + seat.boundRev + ".");
        toast(seat.id + ": OFF — algorithm.");
      }
    }
    return true;
  }

  function setAllSwitchable(aiOn) {
    var changed = 0;
    seats.forEach(function (seat) {
      if (seat.switchable && seat.aiOn !== aiOn) {
        setSeat(seat.id, aiOn, true);
        changed += 1;
        if (aiOn) {
          pushLog(seat.id + " is back. Algorithm off. The order goes to " + supervisorLine(seat) + ".");
        } else {
          pushLog(seat.id + " replaced. The algorithm covers 100% of the primary tasks.");
        }
      }
    });
    if (!changed) {
      toast(aiOn ? "The selected posts are already working as agents." : "The selected posts are already running algorithms.");
      return;
    }
    var summary = aiOn
      ? "Restored " + changed + " posts. Their algorithms are idle."
      : "Replaced " + changed + " posts. Algorithms cover their tasks at 100%.";
    pushLog(summary);
    toast(summary);
    saveAlgoPrefs();
    render();
  }

  function visibleSeats() {
    var q = state.query.trim().toLowerCase();
    return seats.filter(function (seat) {
      if (state.filter !== "all" && seat.dept !== state.filter) return false;
      if (!q) return true;
      return (seat.id + " " + seat.domain + " " + seat.reportsTo).toLowerCase().indexOf(q) !== -1;
    });
  }

  function runQueue(id) {
    var seat = byId[id];
    if (!seat) return;
    if (!seat.aiOn) {
      seat.tasks.forEach(function (task) {
        task.executor = "algorithm";
        task.status = "covered";
        task.coverage = 100;
      });
      pushLog("The algorithm on " + seat.id + " covers " + seat.tasks.length + " tasks at 100% under directive " + seat.boundFrom + " #" + seat.boundRev + ".");
      toast("Algorithm: 100% of tasks on " + seat.id);
      render();
      return;
    }
    var pending = seat.tasks.filter(function (task) { return task.status !== "done"; });
    if (!pending.length) {
      toast(seat.id + " has no tasks in the queue.");
      return;
    }
    var current = pending[0];
    if (current.status === "queued") {
      current.status = "active";
      current.executor = "agent";
      pushLog(seat.id + " started: " + current.title + ". Supervisor: " + supervisorLine(seat) + ".");
    } else if (current.status === "active") {
      current.status = "done";
      current.coverage = 100;
      pushLog(seat.id + " handed over: " + current.title + ".");
    }
    render();
  }

  function issueOrder(text) {
    var clean = text.trim();
    if (!clean) return;
    var target = state.selected && byId[state.selected] ? byId[state.selected] : byId["producer"];
    var named = seats.filter(function (seat) {
      return clean.toLowerCase().indexOf(seat.id) !== -1;
    })[0];
    if (named) target = named;
    var executor = target.aiOn ? "AI agent " + target.id : "Multi-task algorithm on " + target.id;
    var task = {
      id: target.id + "-order-" + Date.now(),
      title: clean,
      detail: "Order from the command center",
      executor: target.aiOn ? "agent" : "algorithm",
      status: target.aiOn ? "active" : "covered",
      coverage: target.aiOn ? 0 : 100,
      order: target.tasks.length
    };
    target.tasks.unshift(task);
    var chain = [label("user"), "producer"];
    if (target.id !== "producer") chain.push(supervisorLine(target));
    chain.push(executor);
    state.flow = chain;
    if (target.tier === 1) {
      var directive = state.directives[target.id];
      directive.rev += 1;
      directive.text = clean;
      var updated = rebindFrom(target.id);
      pushLog("Directive " + target.id + " #" + directive.rev + " updated the algorithms: " + (updated.length ? updated.join(", ") : "none on this line is in algorithm mode") + ". Coverage of every step stays 100%.");
      toast("Directive " + target.id + " #" + directive.rev + ". Algorithms: " + updated.length + ".");
    }
    pushLog("Order accepted by " + executor + ". Chain: " + chain.join(" → ") + ".");
    toast("Order with " + (target.aiOn ? target.id : "the algorithm on " + target.id));
    els.order.value = "";
    render();
  }

  function renderMeters() {
    var c = counts();
    els.aiCount.textContent = c.ai + "/" + c.total;
    els.algoCount.textContent = String(c.algo);
    els.loadCount.textContent = c.busy + "/" + c.total;
  }

  function applyStatus(st) {
    var dc = document.getElementById("doc-count");
    var pc = document.getElementById("progress-pct");
    if (dc) dc.textContent = String(st.documents || 0);
    if (pc) pc.textContent = String(st.progress_percent || 0) + "%";
    var cons = document.getElementById("consequences");
    if (cons) {
      cons.innerHTML = "";
      (st.consequences || []).forEach(function (line) {
        var li = document.createElement("li");
        li.textContent = line;
        cons.appendChild(li);
      });
    }
  }

  function refreshStatus() {
    if (location.protocol !== "http:" || location.hostname !== "127.0.0.1") return;
    var ctrl = new AbortController();
    var t = window.setTimeout(function () { ctrl.abort(); }, 8000);
    fetch("/api/status", { signal: ctrl.signal }).then(function (r) { return r.json(); }).then(applyStatus).catch(function () {}).finally(function () {
      window.clearTimeout(t);
    });
  }

  function renderPool() {
    els.pool.innerHTML = "";
    var pool = seats.filter(function (s) { return s.switchable; });
    els.pool.classList.toggle("hidden", pool.length === 0);
    pool.forEach(function (seat) {
      var chip = document.createElement("div");
      chip.className = "chip " + (seat.aiOn ? "on" : "off");
      var name = document.createElement("button");
      name.type = "button";
      name.className = "chip-name";
      name.textContent = seat.id;
      name.title = "Open the ON/OFF explanation and algorithm steps";
      name.addEventListener("click", function () { openSeat(seat.id); });
      chip.appendChild(name);
      chip.appendChild(switchControl(seat, true));
      els.pool.appendChild(chip);
    });
  }

  function switchControl(seat, labeled) {
    var row = document.createElement("div");
    row.className = "switch-row";
    if (labeled) {
      var off = document.createElement("span");
      off.className = "sw-lab" + (seat.aiOn ? "" : " current");
      off.textContent = "OFF algorithm";
      row.appendChild(off);
    }
    var wrap = document.createElement("span");
    wrap.className = "switch";
    var input = document.createElement("input");
    input.type = "checkbox";
    input.checked = seat.aiOn;
    input.setAttribute("role", "switch");
    input.setAttribute("aria-checked", seat.aiOn ? "true" : "false");
    input.setAttribute("aria-label", seat.id + ": ON CCGS directorate AI agent, OFF multi-task algorithm");
    var knob = document.createElement("i");
    input.addEventListener("change", function (event) {
      event.stopPropagation();
      setSeat(seat.id, input.checked, false);
      render();
    });
    input.addEventListener("click", function (event) { event.stopPropagation(); });
    wrap.appendChild(input);
    wrap.appendChild(knob);
    row.appendChild(wrap);
    if (labeled) {
      var on = document.createElement("span");
      on.className = "sw-lab" + (seat.aiOn ? " current" : "");
      on.textContent = "ON directorate AI";
      row.appendChild(on);
    }
    return row;
  }

  function renderTree() {
    els.tree.innerHTML = "";
    var all = document.createElement("button");
    all.className = "dept-btn";
    all.type = "button";
    all.textContent = "Whole studio";
    if (state.filter === "all") all.setAttribute("aria-current", "true");
    all.addEventListener("click", function () { state.filter = "all"; render(); });
    els.tree.appendChild(all);
    DEPTS.forEach(function (pair) {
      var id = pair[0];
      var title = pair[1];
      var head = document.createElement("button");
      head.type = "button";
      head.className = "dept-btn";
      head.textContent = title;
      if (state.filter === id) head.setAttribute("aria-current", "true");
      head.addEventListener("click", function () { state.filter = id; render(); });
      els.tree.appendChild(head);
      seats.filter(function (s) { return s.dept === id; }).forEach(function (seat) {
        var node = document.createElement("button");
        node.type = "button";
        node.className = "node-btn";
        var dot = document.createElement("i");
        dot.className = "dot " + (seat.aiOn ? "agent" : "algo");
        node.appendChild(dot);
        node.appendChild(document.createTextNode(seat.id));
        if (state.selected === seat.id) node.setAttribute("aria-current", "true");
        node.addEventListener("click", function () { openSeat(seat.id); });
        els.tree.appendChild(node);
      });
    });
  }

  function renderGrid() {
    var list = visibleSeats();
    els.grid.innerHTML = "";
    els.stageTitle.textContent = state.filter === "all"
      ? "Grid of " + seats.length + " UE posts"
      : "Department: " + (DEPTS.filter(function (d) { return d[0] === state.filter; })[0] || ["", ""])[1];
    if (!list.length) {
      var empty = document.createElement("p");
      empty.textContent = "No posts for this filter.";
      els.grid.appendChild(empty);
      return;
    }
    list.forEach(function (seat) {
      var card = document.createElement("article");
      card.className = "card";
      if (state.selected === seat.id) card.setAttribute("aria-current", "true");
      var open = document.createElement("button");
      open.type = "button";
      open.className = "card-open";
      var head = document.createElement("header");
      var h = document.createElement("h3");
      h.textContent = seat.id;
      var badge = document.createElement("span");
      badge.className = "badge " + (seat.aiOn ? "agent" : "algo");
      badge.textContent = seat.aiOn ? "AI agent" : "Algorithm 100%";
      head.appendChild(h);
      head.appendChild(badge);
      var boss = document.createElement("p");
      boss.textContent = "Supervisor: " + supervisorLine(seat);
      var domain = document.createElement("p");
      domain.textContent = seat.domain;
      open.appendChild(head);
      open.appendChild(boss);
      open.appendChild(domain);
      open.addEventListener("click", function () { openSeat(seat.id); });
      card.appendChild(open);
      if (seat.switchable) card.appendChild(switchControl(seat, true));
      els.grid.appendChild(card);
    });
  }

  function renderLog() {
    els.log.innerHTML = "";
    state.log.forEach(function (entry) {
      var li = document.createElement("li");
      var time = document.createElement("time");
      time.textContent = entry.at;
      time.dateTime = entry.at;
      li.appendChild(time);
      li.appendChild(document.createTextNode(entry.text));
      els.log.appendChild(li);
    });
  }

  function renderFlow() {
    els.flow.innerHTML = "";
    state.flow.forEach(function (step) {
      var span = document.createElement("span");
      span.textContent = step;
      els.flow.appendChild(span);
    });
  }

  function modePanel(seat) {
    var spec = window.CCGS_ALGORITHMS[seat.id];
    var box = document.createElement("section");
    box.className = "mode-box";
    var title = document.createElement("h3");
    title.textContent = "Your switch for this post";
    var row = switchControl(seat, true);
    var on = document.createElement("p");
    on.innerHTML = "";
    var onB = document.createElement("b");
    onB.textContent = "ON — CCGS directorate (AI agent).";
    on.appendChild(onB);
    on.appendChild(document.createTextNode(
      " This post is an AI agent. Orders go through " + supervisorLine(seat) +
      ". The agent follows the role, the task card and PROJECT_TRUTH. The multi-task algorithm is idle."
    ));
    var off = document.createElement("p");
    var offB = document.createElement("b");
    offB.textContent = "OFF — multi-task algorithm.";
    off.appendChild(offB);
    off.appendChild(document.createTextNode(
      " The AI agent is not used. A fixed checklist runs at 100% under the tier-1 directive (" +
      apex(seat.id) + "). It does not invent vision, gameplay or balance. Owns: " +
      (spec && spec.owns ? spec.owns : "the post's owns paths") + "."
    ));
    var now = document.createElement("p");
    now.className = "mode-now";
    now.textContent = seat.aiOn
      ? "Current: ON. Directorate AI agent."
      : "Current: OFF. Algorithm bound to " + seat.boundFrom + " #" + seat.boundRev + ".";
    box.appendChild(title);
    box.appendChild(row);
    box.appendChild(now);
    box.appendChild(on);
    box.appendChild(off);
    if (spec) {
      var algoH = document.createElement("h3");
      algoH.textContent = "Algorithm on this post (when OFF)";
      var purpose = document.createElement("p");
      purpose.textContent = spec.purpose || spec.owns;
      var list = document.createElement("ol");
      list.className = "algo-steps";
      spec.steps.forEach(function (step) {
        var li = document.createElement("li");
        var b = document.createElement("b");
        b.textContent = step.title;
        li.appendChild(b);
        li.appendChild(document.createTextNode(" — " + step.detail));
        list.appendChild(li);
      });
      box.appendChild(algoH);
      box.appendChild(purpose);
      box.appendChild(list);
    }
    return box;
  }

  function openSeat(id) {
    state.selected = id;
    els.drawer.classList.add("open");
    els.scrim.classList.remove("hidden");
    renderDrawer();
    renderTree();
    renderGrid();
  }

  function closeDrawer() {
    state.selected = null;
    els.drawer.classList.remove("open");
    els.scrim.classList.add("hidden");
    renderTree();
    renderGrid();
  }

  function renderDrawer() {
    var seat = byId[state.selected];
    els.drawerBody.innerHTML = "";
    if (!seat) return;
    var h = document.createElement("h2");
    h.textContent = seat.id;
    var badge = document.createElement("p");
    badge.className = "badge " + (seat.aiOn ? "agent" : "algo");
    badge.textContent = seat.aiOn
      ? "AI agent · supervisor " + supervisorLine(seat)
      : "Multi-task algorithm · 100% of primary tasks";
    var dl = document.createElement("dl");
    dl.className = "kv";
    var pairs = [
      ["Role", seat.domain],
      ["Tier", "tier " + seat.tier],
      ["Supervisor", supervisorLine(seat)],
      ["Reviewer", seat.peer || "none"],
      ["Mode", modeName(seat)],
      ["Pin", "Unreal " + state.pin]
    ];
    if (seat.tier === 1 && state.directives[seat.id]) {
      pairs.push(["Directive", "#" + state.directives[seat.id].rev + " — " + state.directives[seat.id].text]);
    }
    if (window.CCGS_ALGORITHMS[seat.id]) {
      pairs.push(["Owns", window.CCGS_ALGORITHMS[seat.id].owns]);
      pairs.push(["Update", seat.aiOn ? "The agent runs the post queue." : "Algorithm bound to " + seat.boundFrom + " #" + seat.boundRev]);
    }
    pairs.forEach(function (pair) {
      var dt = document.createElement("dt");
      dt.textContent = pair[0];
      var dd = document.createElement("dd");
      dd.textContent = pair[1];
      dl.appendChild(dt);
      dl.appendChild(dd);
    });
    var queueTitle = document.createElement("h3");
    queueTitle.textContent = seat.aiOn ? "Queue" : "Algorithm — queue covered at 100%";
    var queue = document.createElement("ul");
    queue.className = "queue";
    seat.tasks.forEach(function (task) {
      var li = document.createElement("li");
      var b = document.createElement("b");
      b.textContent = task.title;
      var meta = document.createElement("span");
      meta.textContent = task.status + " · " + (task.executor === "algorithm" ? "algorithm" : "agent");
      li.appendChild(b);
      li.appendChild(meta);
      if (!seat.aiOn) {
        var cover = document.createElement("div");
        cover.className = "cover";
        cover.textContent = "Coverage " + task.coverage + "%";
        li.appendChild(cover);
      }
      queue.appendChild(li);
    });
    var run = document.createElement("button");
    run.type = "button";
    run.className = "btn";
    run.textContent = seat.aiOn ? "Run the next queue step" : "Close the tasks with the algorithm";
    run.addEventListener("click", function () { runQueue(seat.id); });
    els.drawerBody.appendChild(h);
    els.drawerBody.appendChild(badge);
    if (seat.switchable) els.drawerBody.appendChild(modePanel(seat));
    els.drawerBody.appendChild(dl);
    els.drawerBody.appendChild(queueTitle);
    els.drawerBody.appendChild(queue);
    els.drawerBody.appendChild(run);
    var prompt = document.createElement("h3");
    prompt.textContent = "Order for this post";
    var box = document.createElement("textarea");
    box.setAttribute("aria-label", "Order for " + seat.id);
    var send = document.createElement("button");
    send.type = "button";
    send.className = "btn primary";
    send.textContent = "Send to this post";
    send.addEventListener("click", function () {
      var previous = state.selected;
      state.selected = seat.id;
      issueOrder(box.value);
      state.selected = previous;
      box.value = "";
    });
    els.drawerBody.appendChild(prompt);
    els.drawerBody.appendChild(box);
    els.drawerBody.appendChild(send);
  }

  function render() {
    renderMeters();
    renderPool();
    renderTree();
    renderGrid();
    renderLog();
    renderFlow();
    renderDirectives();
    renderSchema();
    if (state.selected) renderDrawer();
  }

  function renderSchema() {
    if (!els.schema || !window.CCGS_PIPELINE) return;
    var pipe = window.CCGS_PIPELINE;
    els.schema.innerHTML = "";
    var head = document.createElement("header");
    var h = document.createElement("h2");
    h.textContent = "Production schema";
    var note = document.createElement("p");
    note.textContent = pipe.edition;
    head.appendChild(h);
    head.appendChild(note);
    els.schema.appendChild(head);
    var cannot = document.createElement("div");
    cannot.className = "cannot";
    pipe.cannot.forEach(function (item) {
      var chip = document.createElement("button");
      chip.type = "button";
      chip.className = "schema-chip stay";
      chip.textContent = item.rule;
      chip.addEventListener("click", function () { openSeat(item.owners[0]); });
      cannot.appendChild(chip);
    });
    els.schema.appendChild(cannot);
    var row = document.createElement("div");
    row.className = "schema-row";
    pipe.steps.forEach(function (step) {
      var card = document.createElement("article");
      card.className = "schema-step " + step.mode;
      var title = document.createElement("h3");
      title.textContent = step.n + ". " + step.title;
      var rule = document.createElement("p");
      rule.textContent = step.rule;
      card.appendChild(title);
      card.appendChild(rule);
      step.owners.forEach(function (id) {
        card.appendChild(schemaLink(id));
      });
      (step.algorithms || []).forEach(function (id) {
        var link = schemaLink(id);
        link.classList.add("algo");
        card.appendChild(link);
      });
      row.appendChild(card);
    });
    els.schema.appendChild(row);
  }

  function schemaLink(id) {
    var button = document.createElement("button");
    button.type = "button";
    button.className = "schema-link";
    var seat = byId[id];
    button.textContent = id + (seat && seat.switchable && !seat.aiOn ? " · algorithm" : "");
    button.addEventListener("click", function () { openSeat(id); });
    return button;
  }

  function renderDirectives() {
    if (!els.directives) return;
    els.directives.innerHTML = "";
    ["creative-director", "technical-director", "producer"].forEach(function (id) {
      var directive = state.directives[id];
      var li = document.createElement("li");
      var b = document.createElement("b");
      b.textContent = id + " #" + directive.rev;
      li.appendChild(b);
      li.appendChild(document.createTextNode(" " + directive.text));
      els.directives.appendChild(li);
    });
  }

  function boot() {
    els.aiCount = document.getElementById("ai-count");
    els.algoCount = document.getElementById("algo-count");
    els.loadCount = document.getElementById("load-count");
    els.pool = document.getElementById("pool");
    els.schema = document.getElementById("schema");
    els.tree = document.getElementById("tree");
    els.grid = document.getElementById("grid");
    els.stageTitle = document.getElementById("stage-title");
    els.log = document.getElementById("log");
    els.directives = document.getElementById("directives");
    els.flow = document.getElementById("flow");
    els.order = document.getElementById("order");
    els.drawer = document.getElementById("drawer");
    els.drawerBody = document.getElementById("drawer-body");
    els.scrim = document.getElementById("scrim");
    els.toasts = document.getElementById("toasts");
    els.search = document.getElementById("search");
    els.gate = document.getElementById("gate");
    els.gateHint = document.getElementById("gate-hint");

    function enterDesk(command, note) {
      document.body.classList.remove("menu-open");
      if (command && navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(command).catch(function () {});
      }
      if (apiOk()) {
        api("/api/session", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ command: command || "desk" })
        }).catch(function () {});
      }
      state.flow = ["user", "menu", command || "desk", "directorate"];
      pushLog(note);
      toast(note);
      render();
      refreshStatus();
    }

    var intakeState = { files: [], start_ok: true, adding_to_existing: false, cost_note: "" };

    function apiOk() {
      return location.protocol === "http:" && location.hostname === "127.0.0.1";
    }

    var inflight = {};
    function api(path, opts) {
      opts = opts || {};
      var ctrl = new AbortController();
      var ms = opts.timeout || 12000;
      var timer = window.setTimeout(function () { ctrl.abort(); }, ms);
      var next = Object.assign({}, opts, { signal: ctrl.signal });
      delete next.timeout;
      return fetch(path, next).then(function (res) {
        return res.json().then(function (body) {
          if (res.status >= 400 && body && !body.message) body.message = "HTTP " + res.status;
          body._http = res.status;
          return body;
        });
      }).finally(function () { window.clearTimeout(timer); });
    }

    function setHealthClass(el, kind) {
      if (!el) return;
      el.classList.remove("ok", "warn", "bad");
      if (kind) el.classList.add(kind);
    }

    function applyTd(data) {
      var el = document.getElementById("td-state");
      if (!el) return;
      if (!data) {
        el.textContent = "desk offline";
        setHealthClass(el, "warn");
        return;
      }
      if (data.start_allowed) {
        el.textContent = "START allowed";
        setHealthClass(el, "ok");
      } else {
        el.textContent = data.message || "research / UPDATE still required";
        setHealthClass(el, "warn");
      }
    }

    function applyWgl(data) {
      var el = document.getElementById("wgl-state");
      var meter = document.getElementById("wgl-meter");
      var box = document.getElementById("meter-wgl");
      var text = "not bound";
      var kind = "warn";
      if (data && data.in_sync) {
        text = "in sync (" + ((data.snapshot_oko || []).length) + " Oko)";
        kind = "ok";
      } else if (data && data.snapshot) {
        text = "snapshot stale — run Sync";
        kind = "warn";
      } else if (data && data.configured) {
        text = "bound, no snapshot";
        kind = "warn";
      } else if (data && data.message) {
        text = "unbound";
      }
      if (el) {
        el.textContent = text;
        setHealthClass(el, kind);
      }
      if (meter) meter.textContent = data && data.in_sync ? "in sync" : (data && data.snapshot ? "stale" : "—");
      if (box) {
        box.classList.toggle("ok", kind === "ok");
        box.classList.toggle("degraded", kind === "warn");
      }
    }

    function applyHealth(data) {
      var el = document.getElementById("load-state");
      var liveEl = document.getElementById("live-state");
      var meter = document.getElementById("host-load");
      var box = document.getElementById("meter-host");
      var hint = document.getElementById("health-hint");
      var v = (data && data.verdict) || "NOT ASSESSED";
      var ram = data && data.ram_percent != null ? data.ram_percent + "% RAM" : "RAM n/a";
      var cpu = data && data.cpu_percent != null ? data.cpu_percent + "% CPU" : "CPU n/a";
      var gpu = data && data.gpu && data.gpu.util_percent != null ? data.gpu.util_percent + "% GPU" : "GPU n/a";
      var live = data && data.live_count != null ? data.live_count + "/" + (data.max_live_steps || 3) : "—";
      var kind = v === "OK" ? "ok" : (v === "DEGRADED" ? "warn" : "bad");
      document.body.classList.toggle("health-overload", v === "OVERLOAD" || v === "STALL");
      if (el) {
        el.textContent = v + " · " + ram + " · " + cpu + " · " + gpu;
        setHealthClass(el, kind);
      }
      if (liveEl) {
        liveEl.textContent = live + " in-progress steps";
        setHealthClass(liveEl, (data && data.live_count >= (data.max_live_steps || 3)) ? "warn" : "ok");
      }
      if (meter) meter.textContent = v === "NOT ASSESSED" ? "—" : v;
      if (box) {
        box.classList.toggle("ok", v === "OK");
        box.classList.toggle("degraded", v === "DEGRADED");
        box.classList.toggle("overload", v === "OVERLOAD" || v === "STALL");
      }
      if (hint && data && data.message) hint.textContent = data.message;
    }

    function refreshReadiness() {
      if (!apiOk()) {
        applyTd(null);
        applyWgl(null);
        applyHealth({ verdict: "NOT ASSESSED", message: "Open CCGS.bat so the desk can report load and WGL." });
        return;
      }
      if (inflight.readiness) return;
      inflight.readiness = true;
      Promise.all([
        api("/api/td-launch", { timeout: 8000 }).catch(function () { return null; }),
        api("/api/wgl", { timeout: 8000 }).catch(function () { return null; }),
        api("/api/health", { timeout: 8000 }).catch(function () { return null; })
      ]).then(function (rows) {
        applyTd(rows[0]);
        applyWgl(rows[1]);
        applyHealth(rows[2] || { verdict: "NOT ASSESSED" });
      }).finally(function () { inflight.readiness = false; });
    }

    function renderIntake() {
      var box = document.getElementById("intake");
      var body = document.getElementById("intake-body");
      var status = document.getElementById("intake-status");
      var note = document.getElementById("cost-note");
      var ackRow = document.getElementById("extra-ack-row");
      var startBtn = document.getElementById("menu-start");
      if (!box || !body) return;
      var files = intakeState.files || [];
      box.classList.toggle("hidden", files.length === 0);
      note.textContent = intakeState.cost_note || "";
      var cons = document.getElementById("consequences");
      if (cons) {
        cons.innerHTML = "";
        (intakeState.consequences || []).forEach(function (line) {
          var li = document.createElement("li");
          li.textContent = line;
          cons.appendChild(li);
        });
      }
      var extras = files.some(function (f) { return f.role === "extra"; }) || intakeState.adding_to_existing;
      ackRow.classList.toggle("hidden", !extras);
      body.innerHTML = "";
      files.forEach(function (item) {
        var tr = document.createElement("tr");
        var td0 = document.createElement("td");
        var cb = document.createElement("input");
        cb.type = "checkbox";
        cb.checked = !!item.approved;
        cb.disabled = !!item.approved;
        cb.setAttribute("data-dest", item.dest);
        td0.appendChild(cb);
        var td1 = document.createElement("td");
        td1.textContent = item.rel;
        var td2 = document.createElement("td");
        td2.textContent = item.dest;
        var td3 = document.createElement("td");
        td3.textContent = item.agent + " · " + item.role;
        tr.appendChild(td0);
        tr.appendChild(td1);
        tr.appendChild(td2);
        tr.appendChild(td3);
        body.appendChild(tr);
      });
      if (!apiOk()) {
        status.textContent = "Open CCGS through CCGS.bat (http://127.0.0.1:8765) so the folder picker can copy files into the kit.";
        startBtn.disabled = false;
        return;
      }
      if (files.length) {
        status.textContent = intakeState.start_ok
          ? "Documents approved. Copy them into the kit, then START. GDD: game-designer. Scenario: you; narrative-director and game-designer read it together."
          : (intakeState.start_reason || "Approve every introduced document before START.");
      }
      startBtn.disabled = files.length > 0 && !intakeState.start_ok;
    }

    function refreshIntake() {
      if (!apiOk()) {
        renderIntake();
        return;
      }
      api("/api/intake").then(function (data) {
        intakeState = data;
        renderIntake();
      }).catch(function () {
        renderIntake();
      });
    }

    function selectedDests() {
      return Array.prototype.map.call(
        document.querySelectorAll("#intake-body input[type=checkbox]:checked"),
        function (el) { return el.getAttribute("data-dest"); }
      );
    }

    document.getElementById("menu-import").addEventListener("click", function () {
      if (!apiOk()) {
        toast("Use CCGS.bat so the Windows folder picker can run.");
        els.gateHint.textContent = "Get GDD and Scenario needs the local desk at http://127.0.0.1:8765 (CCGS.bat).";
        return;
      }
      api("/api/pick").then(function (data) {
        if (data.cancelled) {
          toast("Folder picker cancelled.");
          return;
        }
        intakeState = data;
        renderIntake();
        toast("Folder read. Approve each document. Extra pages lengthen work and raise token use.");
      }).catch(function () {
        toast("Folder picker failed.");
      });
    });

    document.getElementById("intake-approve").addEventListener("click", function () {
      var dests = selectedDests();
      if (!dests.length) {
        toast("Tick the documents you approve.");
        return;
      }
      api("/api/approve", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          dests: dests,
          extra_ack: document.getElementById("extra-ack").checked
        })
      }).then(function (data) {
        if (data.error === "extra_ack_required") {
          toast(data.cost_note || "Tick the warning about longer work and token use.");
          document.getElementById("extra-ack-row").classList.remove("hidden");
          return;
        }
        intakeState.files = data.files;
        intakeState.start_ok = data.start_ok;
        intakeState.start_reason = data.start_reason;
        renderIntake();
        toast(data.start_ok ? "Documents approved." : "Approve the rest before START.");
      });
    });

    document.getElementById("intake-commit").addEventListener("click", function () {
      api("/api/commit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({})
      }).then(function (data) {
        if (!data.ok) {
          toast(data.error || "Copy failed.");
          return;
        }
        intakeState.files = data.files;
        toast("Copied " + data.copied + " file(s). Handoffs: " + ((data.handoffs || []).length) + ".");
        pushLog("Intake copied. GDD → game-designer. Scenario → narrative-director (read-only). " + (data.cost_note || ""));
        refreshStatus();
      });
    });

    document.getElementById("menu-start").addEventListener("click", function () {
      if (document.getElementById("menu-start").disabled) {
        toast(intakeState.start_reason || "Approve introduced documents first.");
        return;
      }
      function goStart() {
        enterDesk("/start", "START. In the chat on this kit folder, type /start. Technical Director research must already be recorded. Agents wait if the host is OVERLOAD.");
      }
      if (!apiOk()) {
        goStart();
        return;
      }
      api("/api/health", { timeout: 8000 }).then(function (load) {
        if (load && (load.verdict === "OVERLOAD" || load.verdict === "STALL")) {
          toast(load.message || "Host overloaded. Wait; do not stack more agents on Unreal.");
          applyHealth(load);
          return;
        }
        return api("/api/td-launch").then(function (data) {
          if (data && data.start_allowed) {
            goStart();
            return;
          }
          toast(data.message || "Technical Director must finish web research and UPDATE before START.");
          applyTd(data);
          if (els.gateHint) {
            els.gateHint.textContent = "Blocked: technical-director runs WebSearch, then td_launch.py research and update. Then START.";
          }
        });
      }).catch(function () {
        goStart();
      });
    });
    document.getElementById("menu-day").addEventListener("click", function () {
      enterDesk("/day-start", "Day start. In the chat on this kit folder, type /day-start.");
    });
    document.getElementById("menu-desk").addEventListener("click", function () {
      enterDesk("", "Studio desk. Switches and orders only. Agents still run in the chat.");
    });
    document.getElementById("menu-chain").addEventListener("click", function () {
      if (!apiOk()) {
        toast("Use CCGS.bat for the Unreal chain.");
        return;
      }
      api("/api/chain", { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}", timeout: 50000 }).then(function (data) {
        toast((data.verdict || "chain") + ": " + (data.message || "dry-run"));
        if (data._http === 503) return;
        pushLog("Unreal chain dry-run: " + JSON.stringify(data.data && data.data.steps || data));
      }).catch(function () {
        toast("Chain timed out. The desk cut the job instead of hanging.");
      });
    });
    function applyVscodeConsent(data) {
      var state = document.getElementById("vscode-state");
      var openBtn = document.getElementById("menu-vscode");
      var ueBtn = document.getElementById("menu-vscode-ue");
      var consent = (data && data.consent) || data || {};
      var use = !!(data && data.use);
      var decided = !!(consent.decided || data.decided);
      var answer = consent.answer || data.answer;
      if (state) {
        state.textContent = (data && data.message) || consent.message
          || "Not decided. Only you approve. YES uses VS Code. NO keeps the kit on Cursor or Claude Code.";
      }
      if (openBtn) openBtn.classList.toggle("hidden", !use);
      if (ueBtn) ueBtn.classList.toggle("hidden", !use);
      if (decided && state && answer) {
        state.textContent = answer === "yes"
          ? "Your answer: YES. VS Code is allowed in this project."
          : "Your answer: NO. VS Code is not used in this project.";
      }
    }
    function refreshVscode() {
      if (!apiOk()) {
        applyVscodeConsent({ use: false, decided: false, message: "Open CCGS.bat to save YES/NO for this project." });
        return;
      }
      api("/api/vscode").then(applyVscodeConsent).catch(function () {
        applyVscodeConsent({ use: false, decided: false });
      });
    }
    function setVscodeConsent(answer) {
      if (!apiOk()) {
        toast("Use CCGS.bat so YES/NO is saved for this project.");
        return;
      }
      api("/api/vscode", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ consent: answer })
      }).then(function (data) {
        applyVscodeConsent(data);
        toast(answer === "yes" ? "YES: VS Code allowed in this project." : "NO: VS Code will not be used.");
        pushLog("VS Code consent: " + answer + " (user)");
      }).catch(function () {
        toast("Could not save YES/NO.");
      });
    }
    function attachVscode(ue) {
      if (!apiOk()) {
        toast("Use CCGS.bat so the desk can launch VS Code.");
        return;
      }
      toast(ue ? "Generating Unreal VS Code files…" : "Opening VS Code…");
      api("/api/vscode", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ue: !!ue })
      }).then(function (data) {
        if (data.verdict === "NEED_USER") {
          applyVscodeConsent(data);
          toast("Answer YES or NO first. VS Code is off until you approve it.");
          return;
        }
        toast(data.message || (data.ok ? "VS Code" : "VS Code attach failed"));
        pushLog("VS Code: " + (data.message || JSON.stringify(data)));
      }).catch(function () {
        toast("VS Code attach failed.");
      });
    }
    document.getElementById("wgl-sync").addEventListener("click", function () {
      if (!apiOk()) {
        toast("Use CCGS.bat so WGL can sync into the kit.");
        return;
      }
      if (inflight.wgl) return;
      inflight.wgl = true;
      toast("Syncing allowlisted WGL overlap…");
      api("/api/wgl", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action: "sync" }),
        timeout: 60000
      }).then(function (data) {
        if (data._http === 503 || data.verdict === "OVERLOAD" || data.verdict === "BUSY" || data.verdict === "STALL") {
          toast(data.message || "Desk refused WGL sync under load.");
          return;
        }
        toast(data.ok ? ("WGL synced: " + ((data.written || []).length) + " files") : (data.message || "WGL sync failed"));
        pushLog("WGL sync: " + (data.message || JSON.stringify({ written: data.written, skipped: data.skipped_oko_off_allowlist })));
        refreshReadiness();
      }).catch(function () {
        toast("WGL sync timed out or failed. The desk did not hang the browser.");
      }).finally(function () { inflight.wgl = false; });
    });
    document.getElementById("vscode-yes").addEventListener("click", function () { setVscodeConsent("yes"); });
    document.getElementById("vscode-no").addEventListener("click", function () { setVscodeConsent("no"); });
    document.getElementById("menu-vscode").addEventListener("click", function () { attachVscode(false); });
    document.getElementById("menu-vscode-ue").addEventListener("click", function () { attachVscode(true); });
    document.getElementById("open-menu").addEventListener("click", function () {
      document.body.classList.add("menu-open");
    });

    document.getElementById("restore-picked").addEventListener("click", function () { setAllSwitchable(true); });
    document.getElementById("replace-picked").addEventListener("click", function () { setAllSwitchable(false); });
    document.getElementById("send-order").addEventListener("click", function () { issueOrder(els.order.value); });
    els.order.addEventListener("keydown", function (event) {
      if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) issueOrder(els.order.value);
    });
    document.getElementById("close-drawer").addEventListener("click", closeDrawer);
    els.scrim.addEventListener("click", closeDrawer);
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") closeDrawer();
      if (event.key === "/" && document.activeElement !== els.search && document.activeElement !== els.order) {
        event.preventDefault();
        els.search.focus();
      }
    });
    els.search.addEventListener("input", function () {
      state.query = els.search.value;
      renderGrid();
    });
    document.getElementById("pin").addEventListener("change", function (event) {
      state.pin = event.target.value;
      pushLog("Preview pin set to Unreal " + state.pin + ". project.yaml is not changed.");
      render();
    });

    var twelve = seats.filter(function (seat) { return seat.switchable; }).map(function (seat) { return seat.id; });
    var algoNow = seats.filter(function (seat) { return seat.switchable && !seat.aiOn; }).map(function (seat) { return seat.id; });
    pushLog("Twelve posts have a per-seat ON/OFF. Default is ON (CCGS directorate AI). This browser remembers your choice. Switchable: " + twelve.join(", ") + ".");
    if (algoNow.length) pushLog("Currently on algorithm (OFF): " + algoNow.join(", ") + ".");
    state.flow = ["user", "directorate", "chosen post", "reviewer"];
    refreshIntake();
    refreshStatus();
    refreshVscode();
    refreshReadiness();
    window.setInterval(function () {
      refreshStatus();
      refreshReadiness();
    }, 10000);
    render();
  }

  if (!window.CCGS_ROSTER || window.CCGS_ROSTER.length !== 39 || !window.CCGS_ALGORITHMS) {
    document.body.textContent = "The roster of 39 UE posts or the algorithm catalog is missing.";
    return;
  }
  installAlgorithms();
  document.addEventListener("DOMContentLoaded", boot);
})();
