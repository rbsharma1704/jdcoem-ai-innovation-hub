/**
 * AI Innovation Hub - Client Application
 * Communicates with modular REST API endpoints under /api/v1.
 * Supports dynamic role switching and comprehensive role views.
 */

let currentUserId = localStorage.getItem("jdcoem_user_id") || "usr-std-01"; // Default or persisted user
let currentUserProfile = null;

// ── Role-to-Nav-Tab Mapping ──────────────────────────────────────────────────
// Each role lists the data-view values the user is ALLOWED to see.
// "ALL" in data-roles attribute means everyone sees it.
const ROLE_NAV_MAP = {
    "STUDENT":              ["view-student-workspace", "view-projects", "view-tracks", "view-tools"],
    "FACULTY_ASSESSOR":     ["view-student-workspace", "view-projects", "view-tracks", "view-tools", "view-architecture-studio", "view-faculty", "view-accreditation-placement"],
    "DEPARTMENT_VALIDATOR": ["view-student-workspace", "view-projects", "view-tracks", "view-tools", "view-architecture-studio", "view-faculty", "view-hod-analytics", "view-accreditation-placement"],
    "PROJECT_EDITOR":       ["view-student-workspace", "view-projects", "view-tracks", "view-tools", "view-architecture-studio", "view-faculty"],
    "HOD":                  ["view-student-workspace", "view-projects", "view-tracks", "view-tools", "view-architecture-studio", "view-faculty", "view-hod-analytics", "view-accreditation-placement"],
    "HUB_COORDINATOR":      ["view-student-workspace", "view-projects", "view-tracks", "view-tools", "view-architecture-studio", "view-coordinator-onboarding"],
    "CLUB_LEAD":            ["view-student-workspace", "view-projects", "view-tracks", "view-tools", "view-architecture-studio", "view-club"],
    "CLUB_MEMBER":          ["view-student-workspace", "view-projects", "view-tracks", "view-tools", "view-architecture-studio", "view-club"],
    "TIL_ADMIN":            ["view-student-workspace", "view-projects", "view-tracks", "view-tools", "view-architecture-studio", "view-faculty", "view-hod-analytics", "view-coordinator-onboarding", "view-club", "view-operations", "view-accreditation-placement"],
    "ACADEMIC_AUTHORITY":   ["view-student-workspace", "view-projects", "view-tracks", "view-tools", "view-architecture-studio", "view-faculty", "view-hod-analytics", "view-accreditation-placement"],
};

const ROLE_LABELS = {
    "STUDENT":              { label: "Student",          color: "#2563eb", bg: "#eff6ff",  icon: "🎓" },
    "FACULTY_ASSESSOR":     { label: "Faculty Assessor", color: "#d97706", bg: "#fffbeb",  icon: "👨‍🏫" },
    "DEPARTMENT_VALIDATOR": { label: "HOD / Validator",  color: "#059669", bg: "#f0fdf4",  icon: "🏛️" },
    "PROJECT_EDITOR":       { label: "Project Editor",   color: "#0284c7", bg: "#f0f9ff",  icon: "📝" },
    "HOD":                  { label: "Head of Dept.",    color: "#059669", bg: "#f0fdf4",  icon: "🏛️" },
    "HUB_COORDINATOR":      { label: "TIL Coordinator",  color: "#7c3aed", bg: "#faf5ff",  icon: "📋" },
    "CLUB_LEAD":            { label: "Club Lead",        color: "#0891b2", bg: "#ecfeff",  icon: "👥" },
    "CLUB_MEMBER":          { label: "Club Member",      color: "#0891b2", bg: "#ecfeff",  icon: "👥" },
    "TIL_ADMIN":            { label: "Super Admin",      color: "#dc2626", bg: "#fef2f2",  icon: "🛡️" },
    "ACADEMIC_AUTHORITY":   { label: "Academic Auth.",   color: "#64748b", bg: "#f8fafc",  icon: "🎓" },
};

/**
 * Applies role-based navigation: shows only relevant nav tabs for the user's roles.
 * Also updates the role context banner below the nav.
 */
function applyRoleNavigation(roles) {
    // Build the set of allowed views from all roles the user holds
    const allowedViews = new Set();

    roles.forEach(role => {
        const cleanRole = role.replace(/^ROLE_/, "");
        const allowed = ROLE_NAV_MAP[cleanRole];
        if (allowed) allowed.forEach(v => allowedViews.add(v));
    });

    // If no recognized roles, show baseline (student)
    if (allowedViews.size === 0) {
        ["view-student-workspace", "view-projects", "view-tracks", "view-tools", "view-architecture-studio"].forEach(v => allowedViews.add(v));
    }

    // Show/hide nav tabs
    document.querySelectorAll(".nav-tab[data-view]").forEach(tab => {
        const view = tab.getAttribute("data-view");
        if (allowedViews.has(view)) {
            tab.style.display = "";
            tab.removeAttribute("data-locked");
        } else {
            tab.style.display = "none";
            tab.setAttribute("data-locked", "true");
        }
    });

    // Role context banner
    const banner = document.getElementById("roleContextBanner");
    if (banner) {
        // Pick the most prominent role for display
        const normalizedRoles = roles.map(r => r.replace(/^ROLE_/, ""));
        const priorityOrder = ["TIL_ADMIN", "HOD", "DEPARTMENT_VALIDATOR", "FACULTY_ASSESSOR", "HUB_COORDINATOR", "CLUB_LEAD", "CLUB_MEMBER", "STUDENT"];
        const primaryRole = priorityOrder.find(p => normalizedRoles.includes(p)) || normalizedRoles[0] || "STUDENT";
        const rl = ROLE_LABELS[primaryRole] || { label: primaryRole, color: "#64748b", bg: "#f8fafc", icon: "👤" };
        const extraRoles = normalizedRoles.filter(r => r !== primaryRole && ROLE_LABELS[r]);
        const extraHtml = extraRoles.map(r => `<span style="font-size:0.68rem; background:${ROLE_LABELS[r].bg}; color:${ROLE_LABELS[r].color}; border-radius:3px; padding:1px 5px; font-weight:600; border:1px solid ${ROLE_LABELS[r].color}22;">${ROLE_LABELS[r].icon} ${ROLE_LABELS[r].label}</span>`).join(" ");

        banner.style.display = "flex";
        banner.style.background = rl.bg;
        banner.style.borderBottom = `1px solid ${rl.color}33`;
        banner.innerHTML = `
            <div style="display:flex; align-items:center; gap:0.5rem; flex-wrap:wrap;">
                <span style="font-size:0.78rem; color:${rl.color}; font-weight:700;">${rl.icon} Logged in as: <strong>${currentUserProfile ? currentUserProfile.display_name : ""}</strong></span>
                <span style="background:${rl.color}; color:white; border-radius:4px; padding:1px 7px; font-size:0.7rem; font-weight:700;">${rl.label}</span>
                ${extraHtml}
                <span style="font-size:0.72rem; color:#94a3b8;">· ${allowedViews.size} section${allowedViews.size > 1 ? 's' : ''} available</span>
            </div>
            <button onclick="openLoginModal()" style="font-size:0.72rem; background:${rl.color}; color:white; border:none; border-radius:4px; padding:3px 9px; cursor:pointer; font-weight:600; white-space:nowrap;">🔄 Switch Role</button>
        `;
    }
}

// Initialize on page load
document.addEventListener("DOMContentLoaded", () => {
    initRoleSwitcher();
    setupNavigation();
    loadProfileAndNavigate();
});

function initRoleSwitcher() {
    // Check if user is logged in
    const saved = localStorage.getItem("jdcoem_user_id");
    if (saved) {
        currentUserId = saved;
    }
}

function openLoginModal() {
    showModal("institutionalLoginModal");
}

function closeLoginModal() {
    closeModal("institutionalLoginModal");
}

function switchLoginTab(tab) {
    document.querySelectorAll(".login-tab-btn").forEach(btn => {
        btn.style.background = "#f8fafc";
        btn.style.color = "#64748b";
        btn.style.borderBottom = "none";
    });
    document.getElementById("loginPanelGoogle").style.display = "none";
    document.getElementById("loginPanelCreds").style.display = "none";
    document.getElementById("loginPanelDemo").style.display = "none";

    const notice = document.getElementById("loginStatusNotice");
    if (notice) notice.style.display = "none";

    if (tab === "google") {
        const b = document.getElementById("loginTabGoogleBtn");
        b.style.background = "white";
        b.style.color = "#1e40af";
        b.style.borderBottom = "2px solid #2563eb";
        document.getElementById("loginPanelGoogle").style.display = "block";
    } else if (tab === "creds") {
        const b = document.getElementById("loginTabCredsBtn");
        b.style.background = "white";
        b.style.color = "#1e40af";
        b.style.borderBottom = "2px solid #2563eb";
        document.getElementById("loginPanelCreds").style.display = "block";
    } else if (tab === "demo") {
        const b = document.getElementById("loginTabDemoBtn");
        b.style.background = "white";
        b.style.color = "#1e40af";
        b.style.borderBottom = "2px solid #2563eb";
        document.getElementById("loginPanelDemo").style.display = "block";
    }
}

function executeGoogleLogin() {
    const email = document.getElementById("loginGoogleEmail").value.trim().toLowerCase();
    const notice = document.getElementById("loginStatusNotice");

    if (!email) {
        showLoginNotice("Please enter your institutional email.", "error");
        return;
    }
    if (!email.endsWith("@jdcoem.ac.in")) {
        showLoginNotice("Access restricted: Email must end with @jdcoem.ac.in", "error");
        return;
    }

    showLoginNotice("Authenticating with Google Workspace...", "info");
    fetch("/api/v1/auth/login-google", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: email })
    })
    .then(async r => {
        const res = await r.json();
        if (!r.ok) {
            showLoginNotice(res.detail || "Authentication Failed", "error");
            return;
        }
        currentUserId = res.data.id;
        localStorage.setItem("jdcoem_user_id", currentUserId);
        showLoginNotice(`✓ Authenticated as ${res.data.display_name}! Redirecting...`, "success");
        setTimeout(() => {
            closeLoginModal();
            loadProfileAndNavigate(true);
        }, 500);
    })
    .catch(err => {
        showLoginNotice("Network error: " + err, "error");
    });
}

function executeCredsLogin() {
    const ident = document.getElementById("loginCredsIdent").value.trim();
    const pass = document.getElementById("loginCredsPass").value.trim();

    if (!ident) {
        showLoginNotice("Please enter your Roll Number or Employee ID.", "error");
        return;
    }

    showLoginNotice("Verifying institutional credentials...", "info");
    fetch("/api/v1/auth/login-credentials", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ identifier: ident, password: pass })
    })
    .then(async r => {
        const res = await r.json();
        if (!r.ok) {
            showLoginNotice(res.detail || "Authentication Failed", "error");
            return;
        }
        currentUserId = res.data.id;
        localStorage.setItem("jdcoem_user_id", currentUserId);
        showLoginNotice(`✓ Welcome ${res.data.display_name}! Redirecting...`, "success");
        setTimeout(() => {
            closeLoginModal();
            loadProfileAndNavigate(true);
        }, 500);
    })
    .catch(err => {
        showLoginNotice("Error: " + err, "error");
    });
}

function selectDemoUser(userId, defaultView) {
    currentUserId = userId;
    localStorage.setItem("jdcoem_user_id", currentUserId);
    closeLoginModal();
    loadProfileAndNavigate(true, defaultView);
}

function logoutUser() {
    localStorage.removeItem("jdcoem_user_id");
    openLoginModal();
}

function showLoginNotice(msg, type) {
    const notice = document.getElementById("loginStatusNotice");
    if (!notice) return;
    notice.style.display = "block";
    if (type === "error") {
        notice.style.background = "#fef2f2";
        notice.style.color = "#b91c1c";
        notice.style.border = "1px solid #fecaca";
    } else if (type === "success") {
        notice.style.background = "#f0fdf4";
        notice.style.color = "#15803d";
        notice.style.border = "1px solid #86efac";
    } else {
        notice.style.background = "#eff6ff";
        notice.style.color = "#1d4ed8";
        notice.style.border = "1px solid #bfdbfe";
    }
    notice.textContent = msg;
}

function setupNavigation() {
    const tabs = document.querySelectorAll(".nav-tab");
    tabs.forEach(tab => {
        tab.addEventListener("click", () => {
            // If tab is locked for this role, show friendly message
            if (tab.getAttribute("data-locked") === "true") {
                const view = tab.getAttribute("data-view");
                const roleName = currentUserProfile ? currentUserProfile.roles.join(", ") : "current role";
                showRoleLockedToast(`🔒 This section is not available for your role (${roleName}). Click "Switch Role" to access.`);
                return;
            }
            tabs.forEach(t => t.classList.remove("active"));
            tab.classList.add("active");
            const targetView = tab.getAttribute("data-view");
            switchView(targetView);
        });
    });
}

function showRoleLockedToast(msg) {
    let toast = document.getElementById("roleLockedToast");
    if (!toast) {
        toast = document.createElement("div");
        toast.id = "roleLockedToast";
        toast.style.cssText = "position:fixed; bottom:1.5rem; left:50%; transform:translateX(-50%); background:#1e293b; color:white; padding:0.75rem 1.25rem; border-radius:8px; font-size:0.84rem; z-index:99999; max-width:460px; text-align:center; box-shadow:0 8px 24px rgba(0,0,0,0.3); display:none;";
        document.body.appendChild(toast);
    }
    toast.textContent = msg;
    toast.style.display = "block";
    clearTimeout(toast._timer);
    toast._timer = setTimeout(() => { toast.style.display = "none"; }, 3500);
}

function switchView(viewId) {
    document.querySelectorAll(".section-view").forEach(s => s.classList.remove("active"));
    const target = document.getElementById(viewId);
    if (target) {
        target.classList.add("active");
        if (viewId === "view-tracks") loadTracks();
        if (viewId === "view-tools") loadTools();
        if (viewId === "view-projects") loadProjects();
        if (viewId === "view-student-workspace") loadStudentWorkspace();
        if (viewId === "view-faculty") loadFacultyReviewQueue();
        if (viewId === "view-hod-analytics") loadHodAnalytics();
        if (viewId === "view-coordinator-onboarding") loadCoordinatorOnboarding();
        if (viewId === "view-club") loadClubTasks();
        if (viewId === "view-operations") loadOperationsDashboard();
        if (viewId === "view-accreditation-placement") loadAccreditationAndPlacement();
        if (viewId === "view-architecture-studio") loadArchitectureStudio();
    }
}

function loadProfileAndNavigate(autoRoute = false, defaultView = null) {
    fetch("/api/v1/me", {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        currentUserProfile = res.data;
        document.getElementById("userGreeting").textContent = `Logged in as: ${currentUserProfile.display_name} [${currentUserProfile.roles.join(", ")}]`;

        // Update header user profile chip
        const avatarEl = document.getElementById("userAvatar");
        const nameEl = document.getElementById("userDisplayName");
        const roleEl = document.getElementById("userRoleBadge");
        const branchEl = document.getElementById("userBranchBadge");

        if (nameEl) nameEl.textContent = currentUserProfile.display_name;
        if (avatarEl) {
            const parts = currentUserProfile.display_name.split(" ");
            const initials = parts.length > 1 ? (parts[0][0] + parts[parts.length - 1][0]).toUpperCase() : parts[0].substring(0, 2).toUpperCase();
            avatarEl.textContent = initials;
        }

        const roles = (currentUserProfile.roles || []).map(r => r.replace(/^ROLE_/, ""));
        let primaryRoleLabel = "Student";
        let defaultTab = "view-student-workspace";

        if (roles.includes("TIL_ADMIN")) {
            primaryRoleLabel = "Super Admin";
            defaultTab = "view-operations";
        } else if (roles.includes("HOD")) {
            primaryRoleLabel = "HOD";
            defaultTab = "view-hod-analytics";
        } else if (roles.includes("FACULTY_ASSESSOR") || roles.includes("DEPARTMENT_VALIDATOR")) {
            primaryRoleLabel = "Faculty";
            defaultTab = "view-faculty";
        } else if (roles.includes("HUB_COORDINATOR")) {
            primaryRoleLabel = "Coordinator";
            defaultTab = "view-coordinator-onboarding";
        } else if (roles.includes("CLUB_LEAD")) {
            primaryRoleLabel = "Club Lead";
            defaultTab = "view-club";
        }

        if (roleEl) roleEl.textContent = primaryRoleLabel;
        if (branchEl) branchEl.textContent = currentUserProfile.department_code || "AIDS";

        // ── Apply role-aware navigation (hide/show tabs) ──
        applyRoleNavigation(roles);

        // Update curriculum admin button visibility
        const isAdmin = roles.some(r => [
            "TIL_ADMIN", "HUB_COORDINATOR", "ACADEMIC_AUTHORITY", "DEPARTMENT_VALIDATOR"
        ].includes(r));
        const adminBtnContainer = document.getElementById("trackAdminControlContainer");
        if (adminBtnContainer) {
            adminBtnContainer.style.display = isAdmin ? "block" : "none";
        }
        
        let targetView = defaultView;
        if (!targetView) {
            if (autoRoute) {
                targetView = defaultTab;
            } else {
                const activeTab = document.querySelector(".nav-tab.active");
                targetView = activeTab ? activeTab.getAttribute("data-view") : defaultTab;
            }
        }

        // Activate corresponding nav tab
        document.querySelectorAll(".nav-tab").forEach(t => {
            if (t.getAttribute("data-view") === targetView) {
                t.classList.add("active");
            } else {
                t.classList.remove("active");
            }
        });

        switchView(targetView);
    })
    .catch(err => console.error("Failed to load profile:", err));
}

// 1. Tracks View (Common Sem 2-4 Core + Sem 5-7 Domain & Branch Specializations)
let studentModulesProgressMap = {};
let _tracksCatalogCache = [];
let _selectedSpecByTrack = {};

function switchTrackSpecTab(trackId, specId) {
    _selectedSpecByTrack[trackId] = specId;
    renderTracksList(_tracksCatalogCache);
}

function loadTracks() {
    // Check admin visibility
    const isAdmin = currentUserProfile && currentUserProfile.roles && (
        currentUserProfile.roles.includes("TIL_ADMIN") ||
        currentUserProfile.roles.includes("HUB_COORDINATOR") ||
        currentUserProfile.roles.includes("ACADEMIC_AUTHORITY") ||
        currentUserProfile.roles.includes("DEPARTMENT_VALIDATOR")
    );
    const adminBtnContainer = document.getElementById("trackAdminControlContainer");
    if (adminBtnContainer) {
        adminBtnContainer.style.display = isAdmin ? "block" : "none";
    }

    const branchCode = currentUserProfile?.department_code || "";

    // 1. Fetch student's self-paced progress across modules
    fetch("/api/v1/tracks/modules/my-progress", {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(pRes => {
        studentModulesProgressMap = pRes.data || {};
    })
    .catch(() => {
        studentModulesProgressMap = {};
    })
    .finally(() => {
        // 2. Fetch tracks with branch recommendations and specializations
        fetch(`/api/v1/tracks?branch=${encodeURIComponent(branchCode)}`)
            .then(r => r.json())
            .then(res => {
                _tracksCatalogCache = res.data || [];
                renderTracksList(_tracksCatalogCache);
                filterTracks();
            });
    });
}

function renderTracksList(tracksArr) {
    const container = document.getElementById("tracksList");
    if (!container) return;
    container.innerHTML = "";

    tracksArr.forEach(trk => {
        const card = document.createElement("div");
        card.className = "card";

        const specs = Array.isArray(trk.specializations) ? trk.specializations : [];
        let activeSpecId = _selectedSpecByTrack[trk.id];
        if (!activeSpecId && specs.length > 0) {
            const branchRec = specs.find(s => s.recommended_for_branch);
            const defSpec = specs.find(s => s.is_default) || specs[0];
            activeSpecId = (branchRec || defSpec).id;
            _selectedSpecByTrack[trk.id] = activeSpecId;
        }
        const activeSpec = specs.find(s => s.id === activeSpecId) || trk.active_specialization || null;

        const targetRoles = (activeSpec && Array.isArray(activeSpec.target_roles) && activeSpec.target_roles.length)
            ? activeSpec.target_roles
            : (Array.isArray(trk.target_roles) ? trk.target_roles : []);
        const certs = (activeSpec && Array.isArray(activeSpec.certifications) && activeSpec.certifications.length)
            ? activeSpec.certifications
            : (Array.isArray(trk.certifications) ? trk.certifications : []);
        const displayAiTools = (activeSpec && Array.isArray(activeSpec.ai_tools_stack) && activeSpec.ai_tools_stack.length)
            ? activeSpec.ai_tools_stack
            : (Array.isArray(trk.ai_tools_stack) ? trk.ai_tools_stack : []);

        const commonMods = Array.isArray(trk.common_core_modules) && trk.common_core_modules.length
            ? trk.common_core_modules
            : (trk.modules || []).filter(m => (m.target_semester || 2) <= 4);
        const specMods = activeSpec && Array.isArray(activeSpec.modules) && activeSpec.modules.length
            ? activeSpec.modules
            : (trk.modules || []).filter(m => (m.target_semester || 2) >= 5);

        // Specialization Switcher Tabs (Sem 5-7)
        const specTabsHtml = specs.length > 1 ? `
            <div style="background:#eff6ff; border:1px solid #bfdbfe; border-radius:8px; padding:0.7rem; margin-bottom:0.9rem;">
                <div style="font-size:0.74rem; font-weight:800; color:#1e3a8a; text-transform:uppercase; margin-bottom:0.45rem; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.35rem;">
                    <span>🧩 Sem 5–7 Specializations (${specs.length} Options · Open to All Branches):</span>
                    <span style="font-size:0.68rem; font-weight:600; color:#1d4ed8;">Select to preview Sem 5–7 syllabus &amp; roles</span>
                </div>
                <div style="display:flex; flex-wrap:wrap; gap:0.4rem;">
                    ${specs.map(sp => {
                        const isSel = activeSpec && sp.id === activeSpec.id;
    return `
                            <button type="button"
                                onclick="switchTrackSpecTab('${trk.id}', '${sp.id}')"
                                style="cursor:pointer; border-radius:20px; padding:4px 11px; font-size:0.74rem; font-weight:700; transition:all 0.15s; border:1px solid ${isSel ? '#1d4ed8' : '#93c5fd'}; background:${isSel ? '#1d4ed8' : 'white'}; color:${isSel ? 'white' : '#1e40af'};">
                                ${sp.recommended_for_branch ? '⭐ ' : ''}${escHtml(sp.name)}
                            </button>
                        `;
                    }).join("")}
                </div>
                ${activeSpec ? `<div style="font-size:0.75rem; color:#334155; margin-top:0.5rem; line-height:1.35;"><strong>${escHtml(activeSpec.name)}:</strong> ${escHtml(activeSpec.description)}</div>` : ""}
            </div>
        ` : (activeSpec ? `
            <div style="background:#f0fdf4; border:1px solid #bbf7d0; border-radius:8px; padding:0.55rem 0.75rem; margin-bottom:0.9rem; font-size:0.76rem; color:#166534;">
                <strong>🎯 Sem 5–7 Continuing Specialization:</strong> ${escHtml(activeSpec.name)} — ${escHtml(activeSpec.description)}
            </div>
        ` : "");

        // Render Target Roles Section
        const rolesHtml = targetRoles.length > 0 ? `
            <div class="track-roles-section" style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:0.75rem; margin-bottom:0.9rem;">
                <div style="font-size:0.78rem; font-weight:700; color:#0f172a; text-transform:uppercase; margin-bottom:0.45rem; display:flex; align-items:center; gap:0.4rem;">
                    💼 Target Industry Roles${activeSpec ? ` (${escHtml(activeSpec.name)})` : ''} &amp; Compensation (India):
                </div>
                <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(240px, 1fr)); gap:0.45rem;">
                    ${targetRoles.map(r => `
                        <div style="background:white; border:1px solid #cbd5e1; border-radius:6px; padding:0.45rem 0.6rem; font-size:0.78rem;">
                            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.2rem;">
                                <strong style="color:#0f172a;">${escHtml(r.title)}</strong>
                                <span style="background:#e0f2fe; color:#0369a1; font-weight:700; font-size:0.72rem; padding:1px 6px; border-radius:4px;">${escHtml(r.salary_lpa)}</span>
                            </div>
                            <div style="color:#64748b; font-size:0.73rem; line-height:1.3; margin-bottom:0.2rem;">${escHtml(r.description)}</div>
                            <div style="color:#0284c7; font-size:0.7rem; font-weight:600;">✨ ${escHtml(r.key_differentiator)}</div>
                        </div>
                    `).join("")}
                </div>
            </div>
        ` : '';

        // Render Certifications Section
        const certsHtml = certs.length > 0 ? `
            <div class="track-certs-section" style="background:#fefce8; border:1px solid #fef08a; border-radius:8px; padding:0.6rem 0.75rem; margin-bottom:1rem;">
                <div style="font-size:0.75rem; font-weight:700; color:#854d0e; text-transform:uppercase; margin-bottom:0.35rem; display:flex; align-items:center; gap:0.4rem;">
                    🏆 Recognized Industry Certifications:
                </div>
                <div style="display:flex; flex-wrap:wrap; gap:0.4rem;">
                    ${certs.map(c => `
                        <a href="${escHtml(c.url)}" target="_blank" rel="noopener" style="text-decoration:none; display:inline-flex; align-items:center; gap:0.3rem; background:white; border:1px solid #fde047; padding:3px 9px; border-radius:20px; font-size:0.74rem; color:#713f12; font-weight:600;">
                            <span>🎓 ${escHtml(c.name)}</span>
                            <span style="background:#fef9c3; color:#a16207; font-size:0.68rem; padding:1px 5px; border-radius:10px;">${escHtml(c.issuer)}</span>
                        </a>
                    `).join("")}
                </div>
            </div>
        ` : '';

        // Render Track / Specialization AI Tools Stack
        const trackAiTools = displayAiTools.length > 0 ? `
            <div class="track-tools-section" style="background:#f5f3ff; border:1px solid #ddd6fe; border-radius:8px; padding:0.75rem; margin-bottom:0.9rem;">
                <div style="font-size:0.78rem; font-weight:700; color:#5b21b6; text-transform:uppercase; margin-bottom:0.45rem; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.4rem;">
                    <span>🤖 Curated AI Tools Stack (${displayAiTools.length} Industry Tools):</span>
                    <span style="font-size:0.68rem; background:#ede9fe; color:#6d28d9; padding:2px 8px; border-radius:12px; font-weight:600;">Industry-Verified Standard</span>
                </div>
                <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(210px, 1fr)); gap:0.45rem;">
                    ${displayAiTools.map(tool => `
                        <div style="background:white; border:1px solid #c4b5fd; border-radius:6px; padding:0.45rem 0.6rem; font-size:0.76rem;">
                            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.15rem;">
                                <a href="${escHtml(tool.url)}" target="_blank" rel="noopener" style="font-weight:700; color:#6d28d9; text-decoration:none;">🔗 ${escHtml(tool.name)}</a>
                                <span style="font-size:0.64rem; background:#ede9fe; color:#6d28d9; padding:1px 5px; border-radius:4px; font-weight:600;">${escHtml(tool.tier || 'Tool')}</span>
                            </div>
                            <div style="font-size:0.68rem; color:#64748b; line-height:1.25;">${escHtml(tool.purpose)}</div>
                        </div>
                    `).join("")}
                </div>
            </div>
        ` : '';

        const enrollSpecId = activeSpec ? activeSpec.id : "";
        card.innerHTML = `
            <div class="card-meta" style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                <div style="display:flex; gap:0.4rem; align-items:center; flex-wrap:wrap;">
                    <span class="badge badge-info">Track ${escHtml(trk.code)}</span>
                    <span class="badge badge-success">v${trk.version} Published</span>
                    <span class="badge badge-info">${commonMods.length + specMods.length} Modules (Sem 2–7)</span>
                </div>
                <button class="btn btn-primary btn-sm" onclick="enrollInTrack('${trk.id}', '${escHtml(trk.name)}', '${enrollSpecId}')" style="font-size:0.75rem; padding:4px 12px; font-weight:700;">
                    🚀 Enroll${activeSpec && specs.length > 1 ? ` (${escHtml(activeSpec.name)})` : ' & Launch Milestones'}
                </button>
            </div>
            <h3 class="card-title">${escHtml(trk.name)}</h3>
            <p style="font-size:0.9rem; color:var(--text-muted); margin-bottom:0.6rem;">${escHtml(trk.description)}</p>
            <div style="font-size:0.75rem; color:#0369a1; background:#f0f9ff; border:1px solid #bae6fd; border-radius:6px; padding:0.35rem 0.65rem; margin-bottom:0.85rem; font-weight:600;">
                🧱 ${escHtml(trk.common_core_summary || 'Sem 2–7 Structured Pathway')}
            </div>

            ${specTabsHtml}
            ${trackAiTools}
            ${rolesHtml}
            ${certsHtml}

            <div style="margin-top:auto;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
                    <h4 style="font-size:0.8rem; text-transform:uppercase; color:#0369a1;">
                        📘 Phase I · Common Core (Semesters 2, 3 &amp; 4):
                    </h4>
                    <span style="font-size:0.72rem; color:var(--text-muted);">100% shared progress</span>
                </div>
                <div class="modules-accordion-list" style="margin-bottom:0.85rem;">
                    ${commonMods.map(m => renderModuleAccordion(m, trk.id)).join("")}
                </div>

                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
                    <h4 style="font-size:0.8rem; text-transform:uppercase; color:#6d28d9;">
                        🚀 Phase II · Sem 5–7 Specialization${activeSpec ? `: ${escHtml(activeSpec.name)}` : ''}:
                    </h4>
                </div>
                <div class="modules-accordion-list">
                    ${specMods.map(m => renderModuleAccordion(m, trk.id)).join("")}
                </div>
            </div>
        `;
        container.appendChild(card);
    });
}

window._moduleCatalogMap = window._moduleCatalogMap || {};

function escHtml(val) {
    if (val === null || val === undefined) return "";
    return String(val)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

function formatCooldownDuration(seconds) {
    if (!seconds || seconds <= 0) return "";
    const hrs = Math.floor(seconds / 3600);
    const mins = Math.ceil((seconds % 3600) / 60);
    if (hrs > 0) return `${hrs}h ${mins}m`;
    return `${mins} min`;
}

function copyPromptFromButton(btn) {
    const promptText = btn.getAttribute("data-prompt-raw") || "";
    if (!promptText) return;
    navigator.clipboard.writeText(promptText).then(() => {
        const orig = btn.textContent;
        btn.textContent = "✓ Copied!";
        setTimeout(() => { btn.textContent = orig; }, 1600);
    }).catch(() => {
        alert("Copy this prompt:\n\n" + promptText);
    });
}

function copyStarterCodeFromButton(btn) {
    const box = btn.closest(".starter-code-box");
    const rawEl = box ? box.querySelector(".starter-code-raw") : null;
    const textToCopy = rawEl ? rawEl.value : "";
    if (!textToCopy) return;
    navigator.clipboard.writeText(textToCopy).then(() => {
        const orig = btn.textContent;
        btn.textContent = "✓ Code Copied!";
        btn.style.borderColor = "#16a34a";
        btn.style.color = "#16a34a";
        setTimeout(() => {
            btn.textContent = orig;
            btn.style.borderColor = "";
            btn.style.color = "";
        }, 1800);
    }).catch(() => {
        alert("Copy this starter code:\n\n" + textToCopy.slice(0, 300) + "...");
    });
}

function toggleModulePhaseChecklist(moduleId, phaseKey, isChecked) {
    window._lastSavedScrollY = window.scrollY;
    fetch(`/api/v1/tracks/modules/${moduleId}/checklist`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({ phase_key: phaseKey, completed: Boolean(isChecked) })
    })
    .then(r => r.json())
    .then(() => {
        if (typeof loadTrackJourney === "function" && document.getElementById("view-track-journey")?.classList.contains("active")) {
            loadTrackJourney();
        } else if (document.getElementById("view-tracks")?.classList.contains("active")) {
            loadTracks();
        } else if (typeof loadTrackJourney === "function") {
            loadTrackJourney();
        }
    })
    .catch(err => console.error("Checklist save error:", err));
}

function togglePracticalTestCase(moduleId, tcId, checkboxEl) {
    const isChecked = Boolean(checkboxEl?.checked);
    const row = checkboxEl?.closest(".tc-row");
    if (row) row.classList.toggle("is-passed", isChecked);
    const container = checkboxEl?.closest(".practical-tc-list");
    if (container) {
        const total = container.querySelectorAll('input[type="checkbox"]').length;
        const passed = container.querySelectorAll('input[type="checkbox"]:checked').length;
        const badge = container.querySelector(".tc-progress-badge");
        if (badge) {
            badge.textContent = `${passed}/${total} Test Cases Passed`;
            badge.className = `badge ${passed === total ? 'badge-success' : 'badge-info'} tc-progress-badge`;
        }
    }
    fetch(`/api/v1/tracks/modules/${moduleId}/checklist`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({ phase_key: tcId, completed: isChecked })
    }).catch(err => console.error("Test case save error:", err));
}

function switchRoadmapTab(uid, tabKey) {
    const shell = document.getElementById(`rm_shell_${uid}`);
    if (!shell) return;
    shell.querySelectorAll(".roadmap-tab-btn").forEach(btn => {
        btn.classList.toggle("active", btn.getAttribute("data-rtab") === tabKey);
    });
    shell.querySelectorAll(".roadmap-panel").forEach(panel => {
        panel.classList.toggle("active", panel.getAttribute("data-rpanel") === tabKey);
    });
}

function selectGuidedLesson(uid, modId, idx) {
    window._activeLessonIndexByMod = window._activeLessonIndexByMod || {};
    window._activeLessonIndexByMod[modId] = idx;
    const shell = document.getElementById(`rm_shell_${uid}`);
    if (!shell) return;
    shell.querySelectorAll(".playlist-item").forEach(btn => {
        btn.classList.toggle("is-active", Number(btn.getAttribute("data-pidx")) === idx);
    });
    shell.querySelectorAll(".lesson-stage-card").forEach(card => {
        card.style.display = (Number(card.getAttribute("data-lidx")) === idx) ? "flex" : "none";
    });
}

function renderComprehensiveModuleRoadmap(modObj, progObj) {
    const rm = modObj?.roadmap;
    if (!rm || !rm.phases) return "";
    const phases = rm.phases;
    const checklist = progObj?.checklist_state || {};
    const modId = modObj.id || modObj.module_id;
    const uid = `${String(modId).replace(/[^a-zA-Z0-9_-]/g, "_")}_${Math.random().toString(36).slice(2, 6)}`;
    const phaseMeta = [
        { key: "phase_1", num: 1, icon: "1", color: "#1e40af" },
        { key: "phase_2", num: 2, icon: "2", color: "#5b21b6" },
        { key: "phase_3", num: 3, icon: "3", color: "#0f766e" },
        { key: "phase_4", num: 4, icon: "4", color: "#92400e" },
    ];

    const doneCount = phaseMeta.filter(pm => checklist[pm.key] === true).length;
    const checkpoints = Array.isArray(rm.checkpoints) ? rm.checkpoints : [];
    const cpDoneCount = checkpoints.filter(cp => checklist[cp.id] === true).length;
    const toolGate = progObj?.tool_evidence_progress || null;
    const perToolMap = {};
    (toolGate?.per_tool_statuses || []).forEach(pt => {
        perToolMap[(pt.tool_name || "").toLowerCase()] = pt;
    });

    const lr = rm.learning_resources || {};
    const lrAll = [
        ...(lr.official_docs_and_articles || []),
        ...(lr.guided_courses_and_labs || []),
        ...(lr.tool_references || []),
    ].filter(x => x.url);
    const toolExamples = Array.isArray(rm.tool_usage_examples) ? rm.tool_usage_examples : [];

    const overviewPanelHtml = `
        ${Array.isArray(rm.concrete_goals) && rm.concrete_goals.length > 0 ? `
            <div style="margin-bottom:0.85rem;">
                <div style="font-size:0.75rem; font-weight:700; text-transform:uppercase; letter-spacing:0.03em; color:var(--text-light); margin-bottom:0.4rem;">Concrete Measurable Goals</div>
                <ul style="margin:0 0 0 1.15rem; font-size:0.83rem; color:var(--text-main); line-height:1.55;">
                    ${rm.concrete_goals.map(g => `<li style="margin-bottom:0.2rem;">${escHtml(g)}</li>`).join("")}
                </ul>
            </div>
        ` : ""}
        ${Array.isArray(rm.industry_skills_taught) && rm.industry_skills_taught.length > 0 ? `
            <div style="margin-bottom:0.85rem;">
                <div style="font-size:0.75rem; font-weight:700; text-transform:uppercase; letter-spacing:0.03em; color:var(--text-light); margin-bottom:0.4rem;">Practical Industry Skills</div>
                <div style="display:flex; flex-wrap:wrap; gap:0.35rem;">
                    ${rm.industry_skills_taught.map(sk => `<span class="badge badge-info">${escHtml(sk)}</span>`).join("")}
                </div>
            </div>
        ` : ""}
        ${rm.starter_code ? `
            <details class="starter-code-box clean-subcard" style="background:#f8fafc;">
                <summary style="cursor:pointer; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                    <strong style="color:var(--text-main); font-size:0.82rem;">Starter Code: <code style="background:#e2e8f0; padding:1px 6px; border-radius:4px; font-size:0.78rem; color:#0f172a;">${escHtml(rm.starter_code.filename || "starter_code.py")}</code></strong>
                    <button type="button" class="btn btn-outline btn-sm" onclick="event.stopPropagation(); copyStarterCodeFromButton(this)">Copy Starter Code</button>
                </summary>
                <div style="margin-top:0.45rem;">
                    ${rm.starter_code.description ? `<div style="font-size:0.76rem; color:var(--text-muted); margin-bottom:0.35rem;">${escHtml(rm.starter_code.description)}</div>` : ''}
                    <textarea class="starter-code-raw" style="display:none;">${escHtml(rm.starter_code.code || '')}</textarea>
                    <pre style="background:#0f172a; color:#f1f5f9; padding:0.75rem; border-radius:8px; font-size:0.74rem; line-height:1.45; overflow-x:auto; max-height:240px; margin:0; font-family:ui-monospace, SFMono-Regular, Menlo, monospace;"><code>${escHtml(rm.starter_code.code || '')}</code></pre>
                </div>
            </details>
        ` : ""}
    `;

    const checkpointsPanelHtml = checkpoints.length > 0 ? `
        <div style="display:flex; flex-direction:column; gap:0.5rem;">
            ${checkpoints.map(cp => {
                const checked = Boolean(checklist[cp.id]);
    return `
                    <label class="clean-subcard" style="display:flex; align-items:flex-start; gap:0.65rem; cursor:pointer; background:${checked ? '#f8fafc' : '#ffffff'}; border-color:${checked ? '#bbf7d0' : 'var(--border-color)'};">
                        <input type="checkbox" ${checked ? "checked" : ""} onchange="toggleModulePhaseChecklist('${modId}', '${escHtml(cp.id)}', this.checked)" style="margin-top:3px; width:16px; height:16px; accent-color:var(--primary-color);">
                        <div style="flex:1; font-size:0.81rem;">
                            <div style="font-weight:600; color:${checked ? 'var(--success-color)' : 'var(--text-main)'};">${escHtml(cp.title)} <span style="font-weight:400; color:var(--text-light);">· ~${cp.estimated_minutes || 45}m</span></div>
                            <div style="color:var(--text-muted); margin-top:2px;"><strong>Verify:</strong> ${escHtml(cp.verification_criteria || '')}</div>
                            <div style="color:var(--primary-color); margin-top:2px; font-size:0.76rem;"><strong>Artifact:</strong> ${escHtml(cp.artifact_expected || '')}</div>
                        </div>
                    </label>
                `;
            }).join("")}
        </div>
    ` : `<p style="color:var(--text-muted); font-size:0.82rem;">No checkpoints configured.</p>`;

    const toolsPanelHtml = toolExamples.length > 0 ? `
        <div style="display:flex; flex-direction:column; gap:0.65rem;">
            ${toolExamples.map(ex => {
                const pt = perToolMap[(ex.tool_name || "").toLowerCase()];
                const st = pt?.status || "pending";
                const stBadge = st === "faculty_verified"
                    ? `<span class="badge badge-success">Verified (${pt.evidence_score}/100)</span>`
                    : (st === "submitted"
                        ? `<span class="badge badge-info" style="color:var(--primary-color); background:var(--primary-light);">Submitted (${pt.evidence_score}/100)</span>`
                        : (st === "needs_revision"
                            ? `<span class="badge badge-danger">Revision Needed</span>`
                            : `<span class="badge badge-warning">Proof Required</span>`));
    return `
                    <div class="clean-subcard">
                        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.45rem; margin-bottom:0.45rem;">
                            <div>
                                <strong style="color:var(--text-main); font-size:0.85rem;">${escHtml(ex.tool_name)}</strong>
                                <span style="color:var(--text-muted); font-size:0.78rem;"> — ${escHtml(ex.scenario || '')}</span>
                            </div>
                            <div style="display:flex; align-items:center; gap:0.35rem;">
                                ${stBadge}
                                <button type="button" class="btn btn-outline btn-sm" data-prompt-raw="${escHtml(ex.example_prompt_or_command || '')}" onclick="copyPromptFromButton(this)">Copy Example</button>
                                <button type="button" class="btn btn-primary btn-sm" onclick="openModuleEvidenceModal('${modId}', '${escHtml(ex.tool_name)}')">${st === 'pending' ? 'Submit Proof' : 'Update Proof'}</button>
                            </div>
                        </div>
                        <pre style="background:#0f172a; color:#e2e8f0; padding:0.55rem 0.7rem; border-radius:6px; font-size:0.74rem; white-space:pre-wrap; margin:0 0 0.4rem 0; font-family:ui-monospace, SFMono-Regular, Menlo, monospace;">${escHtml(ex.example_prompt_or_command || '')}</pre>
                        <div style="font-size:0.77rem; color:var(--success-color);"><strong>Expected:</strong> ${escHtml(ex.expected_output || '')}</div>
                        <div style="font-size:0.77rem; color:var(--danger-color); margin-top:2px;"><strong>Avoid:</strong> ${escHtml(ex.pitfall_to_avoid || '')}</div>
                    </div>
                `;
            }).join("")}
        </div>
    ` : `<p style="color:var(--text-muted); font-size:0.82rem;">No worked examples listed.</p>`;

    const caseAndResourcesHtml = `
        ${rm.case_study ? `
            <div class="clean-subcard" style="margin-bottom:0.85rem;">
                <div style="font-size:0.72rem; font-weight:700; text-transform:uppercase; color:var(--warning-color); margin-bottom:0.2rem;">Real-World Case Study</div>
                <div style="font-weight:700; font-size:0.9rem; color:var(--text-main); margin-bottom:0.4rem;">${escHtml(rm.case_study.title || 'Industry Incident & Architecture')}</div>
                <div style="font-size:0.8rem; color:var(--text-muted); display:flex; flex-direction:column; gap:0.35rem; line-height:1.5;">
                    ${rm.case_study.organization_context ? `<div><strong>Context:</strong> ${escHtml(rm.case_study.organization_context)}</div>` : ""}
                    ${rm.case_study.problem_statement ? `<div><strong>Problem:</strong> ${escHtml(rm.case_study.problem_statement)}</div>` : ""}
                    ${rm.case_study.architecture_and_ai_workflow ? `<div><strong>Architecture &amp; AI Workflow:</strong> ${escHtml(rm.case_study.architecture_and_ai_workflow)}</div>` : ""}
                    ${rm.case_study.pitfalls_resolved ? `<div style="color:var(--danger-color);"><strong>Pitfalls Caught:</strong> ${escHtml(rm.case_study.pitfalls_resolved)}</div>` : ""}
                    ${rm.case_study.measurable_outcome ? `<div style="color:var(--success-color);"><strong>Measured Outcome:</strong> ${escHtml(rm.case_study.measurable_outcome)}</div>` : ""}
                </div>
            </div>
        ` : ""}
        ${Array.isArray(rm.realtime_industry_applications) && rm.realtime_industry_applications.length > 0 ? `
            <div style="margin-bottom:0.85rem;">
                <div style="font-size:0.75rem; font-weight:700; text-transform:uppercase; color:var(--text-light); margin-bottom:0.4rem;">Real-Time Industry Applications</div>
                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(240px, 1fr)); gap:0.6rem;">
                    ${rm.realtime_industry_applications.map(app => `
                        <div class="clean-subcard" style="font-size:0.78rem;">
                            <div style="font-weight:700; color:var(--text-main);">${escHtml(app.sector)} &middot; ${escHtml(app.company_pattern || '')}</div>
                            <div style="color:var(--text-muted); margin-top:3px;">${escHtml(app.live_workflow)}</div>
                            <div style="color:var(--success-color); font-weight:600; margin-top:4px;">KPI: ${escHtml(app.production_kpis)}</div>
                        </div>
                    `).join("")}
                </div>
            </div>
        ` : ""}
        ${lrAll.length > 0 ? `
            <div>
                <div style="font-size:0.75rem; font-weight:700; text-transform:uppercase; color:var(--text-light); margin-bottom:0.4rem;">Curated Learning Resources (${lrAll.length})</div>
                <ul style="margin:0 0 0 1.15rem; font-size:0.8rem; line-height:1.65;">
                    ${lrAll.map(r => `
                        <li>
                            <span class="badge badge-info" style="font-size:0.66rem; margin-right:4px;">${escHtml(r.format || 'Resource')}</span>
                            <a href="${escHtml(r.url)}" target="_blank" rel="noopener" style="color:var(--primary-color); font-weight:600; text-decoration:none;">${escHtml(r.title)}</a>
                            <span style="color:var(--text-light);"> (${escHtml(r.source || '')})</span>
                        </li>
                    `).join("")}
                </ul>
            </div>
        ` : ""}
    `;

    if (rm.guided_course && Array.isArray(rm.guided_course.lessons) && rm.guided_course.lessons.length > 0) {
        const gc = rm.guided_course;
        const lessons = gc.lessons;
        window._activeLessonIndexByMod = window._activeLessonIndexByMod || {};
        const lessonsDone = lessons.filter(l => {
            const cpId = l.hands_on_checkpoint?.id || `cp_${l.step_number}`;
            return Boolean(checklist[cpId]);
        }).length;
        const nextIncompleteIdx = lessons.findIndex(l => {
            const cpId = l.hands_on_checkpoint?.id || `cp_${l.step_number}`;
            return !checklist[cpId];
        });
        const savedIdx = window._activeLessonIndexByMod[modId];
        const openIdx = (typeof savedIdx === "number" && savedIdx >= 0 && savedIdx < lessons.length)
            ? savedIdx
            : (nextIncompleteIdx >= 0 ? nextIncompleteIdx : 0);
        window._activeLessonIndexByMod[modId] = openIdx;

        const totalTools = toolGate ? toolGate.required_tools_count : toolExamples.length;
        const doneTools = toolGate ? toolGate.submitted_tools_count : 0;
        const progressPct = Math.round(((lessonsDone + doneTools) / Math.max(lessons.length + totalTools, 1)) * 100);
        const totalReqTools = toolGate ? toolGate.required_tools_count : toolExamples.length;
        const totalSubTools = toolGate ? toolGate.submitted_tools_count : 0;
        const lessonQuizUnlocked = Boolean(progObj?.quiz_unlocked) || (totalReqTools > 0 && totalSubTools >= totalReqTools);

        const totalPracs = lessons.filter(x => x.lesson_kind !== 'capstone_exam_prep').length || Math.max(lessons.length - 1, 1);
        const isCohesiveMod = Boolean(gc.is_cohesive_pathway || lessons.some(x => x.is_cohesive));

        const playlistHtml = lessons.map((l, idx) => {
            const cpId = l.hands_on_checkpoint?.id || `cp_${l.step_number}`;
            const isDone = Boolean(checklist[cpId]);
            const lQuizSaved = checklist.lesson_quizzes && checklist.lesson_quizzes[l.id];
            const tl = (l.integrated_tools && l.integrated_tools[0]) || null;
            const tlStatus = tl ? (perToolMap[(tl.tool_name || "").toLowerCase()]?.status || "pending") : null;
            const tcs = Array.isArray(l.test_cases) ? l.test_cases : [];
            const tcDone = tcs.filter(tc => Boolean(checklist[tc.id])).length;
            const marksTag = lQuizSaved?.passed
                ? ` · ${lQuizSaved.best_marks ?? Math.round((lQuizSaved.score_percent || 0) * 20 / 100)}/20✓`
                : (tcs.length > 0 && tcDone > 0 ? ` · ${tcDone}/${tcs.length} TC` : '');
            const toolLabel = l.tool_name || (tl ? tl.tool_name : '');
            const subLabel = l.lesson_kind === 'capstone_exam_prep'
                ? `Big Module Exam (Item ${lessons.length})`
                : (toolLabel ? `${toolLabel}${tlStatus === 'submitted' || tlStatus === 'faculty_verified' ? ' ★' : ''}${marksTag}` : 'Setup & Brief');
            return `
                <button type="button" class="playlist-item ${idx === openIdx ? 'is-active' : ''} ${isDone ? 'is-done' : ''}" data-pidx="${idx}" onclick="selectGuidedLesson('${uid}', '${modId}', ${idx})">
                    <span class="playlist-status-dot">${isDone ? '✓' : (l.lesson_kind === 'capstone_exam_prep' ? '★' : l.step_number)}</span>
                    <div style="min-width:0; flex:1;">
                        <div style="font-size:0.78rem; font-weight:700; color:var(--text-main); line-height:1.25;">${escHtml(l.title.replace(/^Choice Slot:\s*/i, '').replace(/^Tool Mastery:\s*/i, ''))}</div>
                        <div style="font-size:0.69rem; color:var(--text-muted); margin-top:2px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">
                            ${escHtml(subLabel)}
                        </div>
                    </div>
                </button>
            `;
        }).join("");

        const stagesHtml = lessons.map((l, idx) => {
            const cp = l.hands_on_checkpoint || {};
            const cpId = cp.id || `cp_${l.step_number}`;
            const isDone = Boolean(checklist[cpId]);
            const lTools = Array.isArray(l.integrated_tools) ? l.integrated_tools : [];
            const tl = lTools[0] || null;
            const lRes = Array.isArray(l.resources) && l.resources.length > 0 ? l.resources : (Array.isArray(l.videos_and_resources) ? l.videos_and_resources : []);
            const lStarter = l.starter_code || null;
            const lApp = l.real_world_application || null;
            const lCase = l.case_study || null;
            const lAssess = l.assessment_profile || null;
            const lQuizMeta = l.lesson_quiz_meta || null;
            const lQuizSaved = (checklist.lesson_quizzes && checklist.lesson_quizzes[l.id]) || null;
            const careerKit = l.career_kit || null;

            const pt = tl ? perToolMap[(tl.tool_name || "").toLowerCase()] : null;
            const tlSt = pt?.status || "pending";
            const glossaryObj = rm.bilingual_glossary || {};
            const textHaystack = `${l.title || ''} ${l.what_you_will_learn || l.aim || l.learning_objective || ''} ${tl?.tool_name || ''} ${tl?.pitfall_to_avoid || ''}`.toLowerCase();
            const matchedGlossary = Object.entries(glossaryObj).filter(([term]) =>
                textHaystack.includes(term.split(' ')[0].toLowerCase()) ||
                ['hallucination', 'schema', 'pii', 'decimal', 'pytest', 'sast'].includes(term.toLowerCase())
            ).slice(0, 6);

            const earnedMarks = lQuizSaved
                ? (lQuizSaved.best_marks ?? Math.round(((lQuizSaved.score_percent || 0) * 20) / 100))
                : null;

            const learnText = l.what_you_will_learn || l.aim || l.learning_objective || '';
            const aiRoleText = l.ai_tool_rationale || l.methodology || (tl?.simple_analogy ? `${tl.simple_analogy}` : '');
            const taskText = l.task || (tl?.scenario ? tl.scenario : learnText);
            const htd = l.how_to_do || {};
            const htdSteps = Array.isArray(htd.steps) && htd.steps.length > 0
                ? htd.steps
                : (Array.isArray(tl?.how_to_use_steps) ? tl.how_to_use_steps : []);
            const promptCmd = htd.prompt_or_command || tl?.worked_example || '';
            const zeroFallback = htd.zero_install_fallback || tl?.zero_install_option || '';
            const toolUrl = htd.tool_url || tl?.url || '';
            const achievedText = l.what_will_be_achieved || l.goal || tl?.expected_output || '';
            const testCases = Array.isArray(l.test_cases) && l.test_cases.length > 0
                ? l.test_cases
                : (Array.isArray(l.acceptance_criteria) ? l.acceptance_criteria.map((ac, ti) => ({ id: `p_${l.step_number}_tc_${ti + 1}`, label: ac })) : []);
            const passedTcCount = testCases.filter(tc => Boolean(checklist[tc.id])).length;
            const evalInfo = l.evaluation || {};
            const isAnchorProofTool = Boolean(evalInfo.is_anchor_proof_tool);
            const anchorProofName = evalInfo.anchor_tool_name || (tl ? tl.tool_name : '');
            const isBigTest = l.lesson_kind === 'capstone_exam_prep';

            return `
                <div class="lesson-stage-card" data-lidx="${idx}" style="display:${idx === openIdx ? 'flex' : 'none'};">
                    <!-- Practical Header -->
                    <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:0.5rem; border-bottom:1px solid var(--border-color); padding-bottom:0.75rem;">
                        <div>
                            <div style="display:flex; align-items:center; gap:0.4rem; flex-wrap:wrap; margin-bottom:0.35rem;">
                                <span class="badge badge-info">${isBigTest ? `Item ${l.step_number} of ${lessons.length} · Big Test` : `Practical ${l.step_number} of ${totalPracs}`}</span>
                                ${l.duration ? `<span class="badge" style="background:#f1f5f9; color:#334155;">⏱ ${escHtml(l.duration)}</span>` : ''}
                                <span class="marks-pill ${lQuizSaved?.passed ? 'is-passed' : ''}">
                                    ${lQuizSaved?.passed ? `✓ ${earnedMarks}/20 Marks` : '20 Marks Test'}
                                </span>
                                ${tl ? `<span class="badge" style="background:#ede9fe; color:#5b21b6;">Tool: ${escHtml(tl.tool_name)}</span>` : ''}
                                ${l.platform ? `<span class="platform-pill">🖥️ ${escHtml(l.platform)}</span>` : ''}
                                ${l.prerequisites ? `<span class="prereq-pill">✅ Prereq: ${escHtml(l.prerequisites)}</span>` : ''}
                                ${isAnchorProofTool ? `<span class="badge badge-warning">★ Anchor Proof Tool</span>` : ''}
                                ${isDone ? `<span class="badge badge-success">Completed ✓</span>` : ''}
                            </div>
                            <h4 style="margin:0; font-size:1.05rem; color:var(--text-main);">${escHtml(l.title.replace(/^Choice Slot:\s*/i, ''))}</h4>
                        </div>
                        <button type="button" class="btn btn-outline btn-sm" onclick="openHintLadderModal('${modId}', '${escHtml(l.id)}')">Stuck? 3-Step Hint</button>
                    </div>

                    <!-- 1. WHAT YOU WILL LEARN & HOW THE AI TOOL WORKS -->
                    <div class="practical-section-box" style="background:#f8fafc;">
                        <div class="practical-section-label">1. What You Will Learn &amp; How the AI Tool Works</div>
                        <div style="font-size:0.83rem; color:var(--text-main); line-height:1.55;">${escHtml(learnText)}</div>
                        ${aiRoleText ? `<div class="ai-role-note"><strong>Why ${escHtml(tl?.tool_name || l.tool_name || 'This AI Tool')}:</strong> ${escHtml(aiRoleText)}</div>` : ''}
                        ${tl?.simple_analogy && !l.is_cohesive ? `<div style="font-size:0.75rem; color:#1e40af; background:#eff6ff; padding:0.4rem 0.6rem; border-radius:6px;"><strong>Asaan Bhasha Mein:</strong> ${escHtml(tl.simple_analogy)}</div>` : ''}
                        ${matchedGlossary.length > 0 ? `
                            <details class="clean-subcard" style="background:#fffbeb; border-color:#fde68a; padding:0.4rem 0.65rem;">
                                <summary style="cursor:pointer; font-size:0.75rem; font-weight:700; color:#92400e;">Plain Words &amp; Hinglish Term Help (${matchedGlossary.length} terms)</summary>
                                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:0.45rem; margin-top:0.4rem; font-size:0.73rem;">
                                    ${matchedGlossary.map(([term, def]) => `
                                        <div style="background:#ffffff; border:1px solid #fef3c7; border-radius:6px; padding:0.35rem 0.5rem;">
                                            <strong style="color:#0f172a; text-transform:uppercase; font-size:0.7rem;">${escHtml(term)}</strong>
                                            <div style="color:#334155; margin-top:2px;">${escHtml(def.plain || def.hi || '')}</div>
                                            ${def.hi ? `<div style="color:#b45309; margin-top:2px;">Hinglish: ${escHtml(def.hi)}</div>` : ''}
                                        </div>
                                    `).join("")}
                                </div>
                            </details>
                        ` : ''}
                    </div>

                    <!-- 2. TUTORIAL & TOOL QUICKSTART -->
                    ${lRes.length > 0 ? `
                        <div class="practical-section-box">
                            <div class="practical-section-label">2. Tutorial &amp; Tool Quickstart (Watch / Read First)</div>
                            <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:0.45rem;">
                                ${lRes.map(r => `
                                    <a href="${escHtml(r.url)}" target="_blank" rel="noopener" class="clean-subcard" style="display:flex; justify-content:space-between; align-items:center; gap:0.45rem; text-decoration:none; padding:0.45rem 0.65rem; background:#fafbfd;">
                                        <div style="min-width:0;">
                                            <div style="font-size:0.77rem; font-weight:600; color:var(--primary-color); white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${escHtml(r.title)}</div>
                                            <div style="font-size:0.69rem; color:var(--text-light);">${escHtml(r.source || '')} ${r.duration ? `· ${escHtml(r.duration)}` : ''}</div>
                                        </div>
                                        <span class="badge ${r.type === 'Video' ? 'badge-warning' : 'badge-info'}" style="flex-shrink:0;">${escHtml(r.type || 'Docs')}</span>
                                    </a>
                                `).join("")}
                            </div>
                        </div>
                    ` : ''}

                    <!-- 3. PROJECT TASK, DOWNLOADS & STARTER CODE -->
                    <div class="practical-section-box" style="background:#fafbfd;">
                        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.4rem;">
                            <div class="practical-section-label">3. Project Task, Downloads &amp; Starter Code</div>
                            ${l.project_name ? `<span style="font-size:0.72rem; font-weight:600; color:#475569;">Project: ${escHtml(l.project_name)}</span>` : ''}
                        </div>
                        <div style="font-size:0.83rem; color:var(--text-main); line-height:1.55;">${escHtml(taskText)}</div>
                        ${Array.isArray(l.sample_files) && l.sample_files.length > 0 ? `
                            <div style="display:flex; flex-direction:column; gap:0.4rem; margin-top:0.25rem;">
                                ${l.sample_files.map(sf => `
                                    <div class="clean-subcard" style="background:#eff6ff; border-color:#bfdbfe; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem; padding:0.5rem 0.7rem;">
                                        <div style="min-width:0; flex:1;">
                                            <div style="font-size:0.79rem; font-weight:700; color:#1e3a8a;">Download Ready: <code>${escHtml(sf.filename)}</code></div>
                                            <div style="font-size:0.73rem; color:#334155; margin-top:2px;">${escHtml(sf.description || '')}</div>
                                        </div>
                                        <a href="${escHtml(sf.url)}" download="${escHtml(sf.filename)}" class="btn btn-primary btn-sm" style="flex-shrink:0;">Download ${escHtml(sf.filename)} ↓</a>
                                    </div>
                                `).join("")}
                            </div>
                        ` : ''}
                        ${lApp ? `<div style="font-size:0.75rem; color:var(--text-muted);"><strong>Industry Context (${escHtml(lApp.sector || 'Real Workflow')}):</strong> ${escHtml(lApp.live_workflow || '')}</div>` : ''}
                        ${lStarter ? `
                            <details class="starter-code-box clean-subcard" style="background:#ffffff; margin-top:0.25rem;" open>
                                <summary style="cursor:pointer; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                                    <strong style="color:var(--text-main); font-size:0.79rem;">Starter Code: <code style="background:#e2e8f0; padding:1px 6px; border-radius:4px; font-size:0.75rem; color:#0f172a;">${escHtml(lStarter.filename || "starter_code.py")}</code></strong>
                                    <button type="button" class="btn btn-outline btn-sm" onclick="event.stopPropagation(); copyStarterCodeFromButton(this)">Copy Starter Code</button>
                                </summary>
                                <div style="margin-top:0.45rem;">
                                    ${lStarter.description ? `<div style="font-size:0.74rem; color:var(--text-muted); margin-bottom:0.35rem;">${escHtml(lStarter.description)}</div>` : ''}
                                    <textarea class="starter-code-raw" style="display:none;">${escHtml(lStarter.code || '')}</textarea>
                                    <pre style="background:#0f172a; color:#f1f5f9; padding:0.7rem; border-radius:8px; font-size:0.72rem; line-height:1.45; overflow-x:auto; max-height:200px; margin:0; font-family:ui-monospace, SFMono-Regular, Menlo, monospace;"><code>${escHtml(lStarter.code || '')}</code></pre>
                                </div>
                            </details>
                        ` : ''}
                    </div>

                    <!-- 4. STEP-BY-STEP INSTRUCTIONS -->
                    <div class="practical-section-box">
                        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.45rem;">
                            <div class="practical-section-label">4. Step-by-Step Instructions</div>
                            ${toolUrl ? `<a href="${escHtml(toolUrl)}" target="_blank" rel="noopener" class="btn btn-outline btn-sm">Open ${escHtml(tl?.tool_name || l.tool_name || 'Tool')} ↗</a>` : ''}
                        </div>
                        ${zeroFallback ? `<div style="font-size:0.75rem; color:#166534; background:#f0fdf4; padding:0.4rem 0.6rem; border-radius:6px;"><strong>4GB Laptop / Browser Option:</strong> ${escHtml(zeroFallback)}</div>` : ''}
                        ${htdSteps.length > 0 ? `
                            <ol class="lesson-step-list" style="margin:0.2rem 0 0.25rem 1.2rem; font-size:0.81rem; color:var(--text-main); line-height:1.55;">
                                ${htdSteps.map(st => `<li style="margin-bottom:0.25rem;">${escHtml(st)}</li>`).join("")}
                            </ol>
                        ` : ''}
                        ${promptCmd ? `
                            <div class="clean-subcard" style="background:#fafbfd; margin-top:0.2rem;">
                                <div style="display:flex; justify-content:space-between; align-items:center; gap:0.5rem; margin-bottom:0.35rem;">
                                    <strong style="font-size:0.77rem; color:var(--text-main);">Copy Prompt / Command:</strong>
                                    <button type="button" class="btn btn-outline btn-sm" data-prompt-raw="${escHtml(promptCmd)}" onclick="copyPromptFromButton(this)">Copy Prompt / Command</button>
                                </div>
                                <pre style="background:#0f172a; color:#e2e8f0; padding:0.55rem 0.7rem; border-radius:6px; font-size:0.73rem; white-space:pre-wrap; margin:0; font-family:ui-monospace, SFMono-Regular, Menlo, monospace;">${escHtml(promptCmd)}</pre>
                            </div>
                        ` : ''}
                        ${tl?.pitfall_to_avoid ? `
                            <div style="font-size:0.76rem; color:#b91c1c; background:#fef2f2; border:1px solid #fecaca; border-radius:6px; padding:0.45rem 0.65rem;">
                                <strong>Watch Out (Catch This Mistake Manually):</strong> ${escHtml(tl.pitfall_to_avoid)}
                            </div>
                        ` : ''}
                    </div>

                    <!-- 5. EXPECTED OUTCOME & INTERACTIVE TEST CASES -->
                    <div class="practical-section-box practical-tc-list">
                        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.4rem;">
                            <div class="practical-section-label">5. Expected Outcome &amp; Test Cases</div>
                            <span class="badge ${passedTcCount === testCases.length && testCases.length > 0 ? 'badge-success' : 'badge-info'} tc-progress-badge">${passedTcCount}/${testCases.length} Test Cases Passed</span>
                        </div>
                        <div style="font-size:0.82rem; color:#1e3a8a; background:#eff6ff; border:1px solid #bfdbfe; border-radius:6px; padding:0.45rem 0.65rem; line-height:1.5;">
                            <strong>What You Achieve:</strong> ${escHtml(achievedText)}
                        </div>
                        <div style="display:flex; flex-direction:column; gap:0.4rem; margin-top:0.2rem;">
                            ${testCases.map(tc => {
                                const tcChecked = Boolean(checklist[tc.id]);
                                return `
                                    <label class="tc-row ${tcChecked ? 'is-passed' : ''}" style="display:flex; align-items:flex-start; gap:0.55rem; cursor:pointer; font-size:0.8rem;">
                                        <input type="checkbox" ${tcChecked ? "checked" : ""} onchange="togglePracticalTestCase('${modId}', '${escHtml(tc.id)}', this)" style="margin-top:3px; width:15px; height:15px; accent-color:#16a34a;">
                                        <span style="flex:1; color:var(--text-main); line-height:1.4;">${escHtml(tc.label)}</span>
                                    </label>
                                `;
                            }).join("")}
                        </div>
                    </div>

                    ${isBigTest && lCase ? `
                        <div class="clean-subcard" style="background:#fafbfd; font-size:0.79rem;">
                            <strong style="color:var(--text-main);">Capstone Case Study: ${escHtml(lCase.title || '')}</strong>
                            <div style="color:var(--text-muted); margin-top:3px;">${escHtml(lCase.problem_statement || '')}</div>
                            <div style="color:var(--success-color); margin-top:3px;"><strong>Target Outcome:</strong> ${escHtml(lCase.measurable_outcome || '')}</div>
                        </div>
                    ` : ''}

                    ${careerKit ? `
                        <div class="career-kit-card">
                            <div class="practical-section-label" style="color:#6d28d9;">Capstone Career Kit (Resume, Demo &amp; Interview Prep)</div>
                            ${careerKit.resume_bullet ? `<div style="font-size:0.8rem; color:#1e1b4b;"><strong>Resume Bullet:</strong> ${escHtml(careerKit.resume_bullet)}</div>` : ''}
                            ${careerKit.demo_script ? `<div style="font-size:0.78rem; color:#312e81;"><strong>2-Minute Demo Script:</strong> ${escHtml(careerKit.demo_script)}</div>` : ''}
                            ${Array.isArray(careerKit.interview_questions) && careerKit.interview_questions.length > 0 ? `
                                <details style="margin-top:0.15rem;">
                                    <summary style="cursor:pointer; font-size:0.77rem; font-weight:700; color:#5b21b6;">Likely Internship Interview Questions (${careerKit.interview_questions.length})</summary>
                                    <div style="display:flex; flex-direction:column; gap:0.35rem; margin-top:0.35rem;">
                                        ${careerKit.interview_questions.map((iq, qi) => `
                                            <div class="career-kit-q">
                                                <div style="font-weight:700; color:#0f172a;">Q${qi + 1}: ${escHtml(iq.q || '')}</div>
                                                <div style="color:#334155; margin-top:2px;">Answer Key: ${escHtml(iq.a || '')}</div>
                                            </div>
                                        `).join("")}
                                    </div>
                                </details>
                            ` : ''}
                        </div>
                    ` : ''}

                    <!-- 6. EVALUATION & 20-MARKS PRACTICAL TEST -->
                    <div class="practical-section-box" style="background:#fafbfd;">
                        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.4rem;">
                            <div class="practical-section-label">6. Evaluation &amp; 20-Marks Practical Test</div>
                            <span class="marks-pill ${lQuizSaved?.passed ? 'is-passed' : ''}">
                                ${lQuizSaved ? `Best: ${earnedMarks}/20 Marks (${lQuizSaved.score_percent}%)` : '5 Questions × 4 Marks = 20 Marks (Pass ≥ 16/20)'}
                            </span>
                        </div>
                        <div style="font-size:0.79rem; color:var(--text-muted); line-height:1.45;">
                            ${escHtml(evalInfo.criteria || cp.verification_criteria || 'Check off the Test Cases above and pass the 20-Marks Practical Test.')}
                        </div>
                        <div style="display:flex; gap:0.5rem; flex-wrap:wrap; align-items:center; margin-top:0.25rem;">
                            ${lQuizMeta ? `
                                <button type="button" class="btn ${lQuizSaved?.passed ? 'btn-outline' : 'btn-primary'} btn-sm" onclick="openLessonQuizModal('${modId}', '${escHtml(l.id)}', '${escHtml(l.title)}')">
                                    ${lQuizSaved?.passed ? `✓ 20-Marks Test Passed (${earnedMarks}/20) · Retake` : `Take 20-Marks Practical Test (Pass ≥16/20)`}
                                </button>
                            ` : ''}
                            ${isAnchorProofTool && anchorProofName ? `
                                <button type="button" class="btn ${tlSt === 'pending' ? 'btn-primary' : 'btn-outline'} btn-sm" onclick="openModuleEvidenceModal('${modId}', '${escHtml(anchorProofName)}')">
                                    ${tlSt === 'pending' ? `★ Submit Anchor Proof (${anchorProofName})` : `✓ Anchor Proof Saved (${pt?.evidence_score || 80}/100) · Update`}
                                </button>
                            ` : ''}
                            ${isBigTest && lAssess ? (
                                lessonQuizUnlocked ? `
                                    <button type="button" class="btn btn-primary btn-sm" onclick="openCompetencyQuiz('${modId}', '${escHtml(modObj.code || '')}', '${escHtml(modObj.title || '')}')">🏆 Start Big Final Module Exam (≥${lAssess.passing_score_percent || 70}%)</button>
                                ` : `
                                    <button type="button" class="btn btn-outline btn-sm" onclick="openModuleEvidenceModal('${modId}')">Submit Anchor Proofs (${totalSubTools}/${totalReqTools}) to Unlock Big Final Exam</button>
                                `
                            ) : ''}
                            <button type="button" class="btn btn-outline btn-sm" onclick="toggleModulePhaseChecklist('${modId}', '${escHtml(cpId)}', ${!isDone})">
                                ${isDone ? '✓ Practical Completed' : 'Mark Practical Done'}
                            </button>
                        </div>

                        <!-- Previous / Next Navigation -->
                        <div style="display:flex; justify-content:space-between; align-items:center; padding-top:0.55rem; margin-top:0.35rem; border-top:1px solid var(--border-color);">
                            <button type="button" class="btn btn-outline btn-sm" ${idx === 0 ? 'disabled style="opacity:0.45; cursor:default;"' : `onclick="selectGuidedLesson('${uid}', '${modId}', ${idx - 1})"`}>← Previous Practical</button>
                            ${idx < lessons.length - 1 ? `
                                <button type="button" class="btn btn-primary btn-sm" onclick="selectGuidedLesson('${uid}', '${modId}', ${idx + 1})">${idx === lessons.length - 2 ? 'Go to Big Final Test →' : 'Next Practical →'}</button>
                            ` : `<span style="font-size:0.75rem; font-weight:600; color:var(--success-color);">All ${totalPracs} Practicals &amp; Final Exam Ready</span>`}
                        </div>
                    </div>
                </div>
            `;
        }).join("");

        const toolsCoveredCount = Array.isArray(rm.tools_15_20_coverage) ? rm.tools_15_20_coverage.length : (gc.tool_roles_count || 15);
        return `
            <div id="rm_shell_${uid}" class="roadmap-shell">
                <div class="roadmap-header">
                    <div style="flex:1; min-width:220px;">
                        <div style="font-weight:700; color:var(--text-main); font-size:0.9rem;">${totalPracs} Industry Practicals (${toolsCoveredCount} ${isCohesiveMod ? 'Core ' : ''}AI Tools) + Big Final Test ${rm.estimated_time ? `<span style="font-weight:500; font-size:0.76rem; color:var(--text-muted);">(${escHtml(rm.estimated_time)})</span>` : ''}</div>
                        <div style="font-size:0.76rem; color:var(--text-muted); margin-top:2px;">Pick Practical 1–${totalPracs} on the left, follow Steps 1–6 on the right, and score ≥16/20 on each Practical Test.</div>
                        ${rm.module_project_thread ? `<div style="font-size:0.74rem; color:#1e40af; margin-top:4px;"><strong>What You Build:</strong> ${escHtml(rm.module_project_thread)}${rm.resume_bullet ? ` · <strong>Resume Win:</strong> ${escHtml(rm.resume_bullet)}` : ''}</div>` : ''}
                    </div>
                    <div style="display:flex; gap:0.4rem; align-items:center; flex-wrap:wrap;">
                        <span class="badge ${lessonsDone === lessons.length ? 'badge-success' : 'badge-info'}">${lessonsDone}/${lessons.length} Done</span>
                        <span class="badge ${doneTools >= totalTools && totalTools > 0 ? 'badge-success' : 'badge-warning'}">${doneTools}/${totalTools} Anchor Proofs</span>
                    </div>
                </div>
                <div class="course-player-grid">
                    <div class="course-playlist" role="tablist" aria-label="Module Practicals">
                        ${playlistHtml}
                    </div>
                    <div>
                        ${stagesHtml}
                    </div>
                </div>
            </div>
        `;
    }

    return `
        <div id="rm_shell_${uid}" class="roadmap-shell">
            <div class="roadmap-header">
                <div>
                    <div style="display:flex; align-items:center; gap:0.5rem; flex-wrap:wrap;">
                        <strong style="color:var(--text-main); font-size:0.9rem;">${escHtml(rm.student_friendly_title || "Comprehensive Mastery Roadmap")}</strong>
                        ${rm.difficulty_level ? `<span class="badge badge-info">${escHtml(rm.difficulty_level)}</span>` : ""}
                        ${rm.estimated_time ? `<span style="font-size:0.74rem; color:var(--text-light); font-weight:600;">${escHtml(rm.estimated_time)}</span>` : ""}
                    </div>
                    ${rm.overview_goal ? `<div style="font-size:0.79rem; color:var(--text-muted); margin-top:3px; line-height:1.45;">${escHtml(rm.overview_goal)}</div>` : ""}
                </div>
                <span class="badge ${doneCount === 4 ? 'badge-success' : 'badge-info'}">
                    ${doneCount}/4 Phases Checked
                </span>
            </div>

            <div class="roadmap-tabs" role="tablist">
                <button type="button" class="roadmap-tab-btn active" data-rtab="overview" onclick="switchRoadmapTab('${uid}', 'overview')">Overview &amp; Goals</button>
                <button type="button" class="roadmap-tab-btn" data-rtab="checkpoints" onclick="switchRoadmapTab('${uid}', 'checkpoints')">Checkpoints (${cpDoneCount}/${checkpoints.length})</button>
                <button type="button" class="roadmap-tab-btn" data-rtab="phases" onclick="switchRoadmapTab('${uid}', 'phases')">4-Phase Guide (${doneCount}/4)</button>
                <button type="button" class="roadmap-tab-btn" data-rtab="tools" onclick="switchRoadmapTab('${uid}', 'tools')">Tools &amp; Examples (${toolGate ? `${toolGate.submitted_tools_count}/${toolGate.required_tools_count}` : toolExamples.length})</button>
                <button type="button" class="roadmap-tab-btn" data-rtab="cases" onclick="switchRoadmapTab('${uid}', 'cases')">Case Study &amp; Resources</button>
            </div>

            <div class="roadmap-panel active" data-rpanel="overview">${overviewPanelHtml}</div>
            <div class="roadmap-panel" data-rpanel="checkpoints">${checkpointsPanelHtml}</div>
            <div class="roadmap-panel" data-rpanel="tools">${toolsPanelHtml}</div>
            <div class="roadmap-panel" data-rpanel="cases">${caseAndResourcesHtml}</div>
            <div class="roadmap-panel" data-rpanel="phases">
                <div style="display:flex; flex-direction:column; gap:0.55rem;">
                    ${phaseMeta.map(pm => {
                        const p = phases[pm.key];
                        if (!p) return "";
                        const checked = Boolean(checklist[pm.key]);
    return `
                            <details class="clean-subcard" style="padding:0.6rem 0.8rem;">
                                <summary style="cursor:pointer; display:flex; justify-content:space-between; align-items:center; gap:0.5rem; font-size:0.83rem; font-weight:600; color:var(--text-main);">
                                    <span style="display:flex; align-items:center; gap:0.5rem;">
                                        <input type="checkbox" ${checked ? "checked" : ""} onclick="event.stopPropagation(); toggleModulePhaseChecklist('${modId}', '${pm.key}', this.checked)" title="Mark Phase ${pm.num} Study Completed" style="width:15px; height:15px; cursor:pointer; accent-color:var(--primary-color);">
                                        <span>Phase ${pm.num}: ${escHtml(p.title)}</span>
                                    </span>
                                    <span class="badge badge-info">${escHtml(p.duration || "2-3 Hours")}</span>
                                </summary>
                                <div style="margin-top:0.55rem; padding-top:0.55rem; border-top:1px solid var(--border-color); font-size:0.8rem; color:var(--text-muted); line-height:1.55;">
                                    ${Array.isArray(p.concepts) ? `
                                        <div style="margin-bottom:0.45rem;">
                                            <strong style="color:var(--text-main);">Core Concepts:</strong>
                                            <ul style="margin:0.2rem 0 0 1.2rem;">
                                                ${p.concepts.map(c => `<li>${escHtml(c)}</li>`).join("")}
                                            </ul>
                                        </div>
                                    ` : ""}
                                    ${p.why_it_matters ? `
                                        <div style="border-left:2px solid var(--primary-color); padding:0.35rem 0.6rem; margin-bottom:0.45rem; font-size:0.78rem; color:var(--text-main); background:var(--bg-secondary);">
                                            <strong>Why Industry Cares:</strong> ${escHtml(p.why_it_matters)}
                                        </div>
                                    ` : ""}
                                    ${Array.isArray(p.study_tasks) ? `
                                        <div style="margin-bottom:0.4rem;">
                                            <strong style="color:var(--text-main);">Action Steps:</strong>
                                            <ul style="margin:0.2rem 0 0 1.2rem;">
                                                ${p.study_tasks.map(t => `<li>${escHtml(t)}</li>`).join("")}
                                            </ul>
                                        </div>
                                    ` : ""}
                                    ${Array.isArray(p.prompt_recipes) ? `
                                        <div style="margin-bottom:0.5rem;">
                                            <strong style="color:var(--text-main);">Starter Prompt Recipes:</strong>
                                            ${p.prompt_recipes.map(pr => `
                                                <div class="clean-subcard" style="margin-top:0.35rem; background:#fafbfd;">
                                                    <div style="display:flex; justify-content:space-between; align-items:center; gap:0.5rem; margin-bottom:0.25rem;">
                                                        <span style="font-weight:600; color:var(--text-main); font-size:0.77rem;">${escHtml(pr.tool)}: ${escHtml(pr.title)}</span>
                                                        <button type="button" class="btn btn-outline btn-sm" data-prompt-raw="${escHtml(pr.prompt)}" onclick="copyPromptFromButton(this)">Copy Prompt</button>
                                                    </div>
                                                    <code style="display:block; white-space:pre-wrap; font-size:0.74rem; color:var(--text-muted);">${escHtml(pr.prompt)}</code>
                                                </div>
                                            `).join("")}
                                        </div>
                                    ` : ""}
                                    ${Array.isArray(p.hallucination_traps) ? `
                                        <div style="background:var(--danger-bg); border:1px solid #fecaca; border-radius:6px; padding:0.5rem; margin-top:0.4rem; color:var(--danger-color);">
                                            <strong style="font-size:0.76rem;">Failure Traps to Catch Manually:</strong>
                                            <ul style="margin:0.2rem 0 0 1.2rem; font-size:0.76rem;">
                                                ${p.hallucination_traps.map(ht => `<li>${escHtml(ht)}</li>`).join("")}
                                            </ul>
                                        </div>
                                    ` : ""}
                                    ${p.project_brief ? `<div style="margin-top:0.4rem;"><strong style="color:var(--text-main);">Deliverable Spec:</strong> ${escHtml(p.project_brief)}</div>` : ""}
                                    ${Array.isArray(p.definition_of_done) ? `
                                        <div style="margin-top:0.4rem;">
                                            <strong style="color:var(--text-main);">Definition of Done:</strong>
                                            <ul style="margin:0.2rem 0 0 1.2rem;">
                                                ${p.definition_of_done.map(d => `<li>${escHtml(d)}</li>`).join("")}
                                            </ul>
                                        </div>
                                    ` : ""}
                                    ${p.target_metric ? `<div style="margin-top:0.35rem;"><span class="badge badge-success">Target: ${escHtml(p.target_metric)}</span></div>` : ""}
                                    ${Array.isArray(p.mock_viva_questions) ? `
                                        <div class="clean-subcard" style="margin-top:0.45rem; background:#fafbfd;">
                                            <strong style="color:var(--text-main); font-size:0.76rem;">Self-Check Viva Questions:</strong>
                                            <ol style="margin:0.2rem 0 0 1.2rem; font-size:0.76rem;">
                                                ${p.mock_viva_questions.map(vq => `<li>${escHtml(vq)}</li>`).join("")}
                                            </ol>
                                        </div>
                                    ` : ""}
                                </div>
                            </details>
                        `;
                    }).join("")}
                </div>
            </div>
        </div>
    `;
}

function renderModuleAccordion(m, trackCtxId) {
    window._moduleCatalogMap[m.id] = m;
    const accKey = trackCtxId ? `${trackCtxId}::${m.id}` : m.id;
    const resourceLinks = Array.isArray(m.resource_links) ? m.resource_links : [];
    const curatedCourses = Array.isArray(m.curated_courses) ? m.curated_courses : [];
    const roleSkills = Array.isArray(m.role_skills) ? m.role_skills : [];
    const aiTools = Array.isArray(m.ai_tools) ? m.ai_tools : [];

    const myProgress = studentModulesProgressMap[m.id];
    const toolGate = myProgress?.tool_evidence_progress || null;
    const reqToolsCount = toolGate ? toolGate.required_tools_count : aiTools.length;
    const subToolsCount = toolGate ? toolGate.submitted_tools_count : 0;
    const evStatus = myProgress?.evidence_status || "pending";
    const cooldownSec = myProgress?.cooldown_remaining_seconds || 0;
    const quizUnlocked = Boolean(myProgress?.quiz_unlocked);

    let progressBadge = `<span class="badge badge-info" style="font-size:0.7rem;">🌱 Guided Lab Ready (${subToolsCount}/${reqToolsCount} Tools)</span>`;
    let isCompleted = false;
    let isInProgress = false;
    if (myProgress) {
        if (myProgress.status === "completed") {
            const facText = evStatus === "faculty_verified" ? " · Faculty Audited" : " · Pending Faculty Audit";
            progressBadge = `<span class="badge badge-success" style="font-size:0.7rem;">🏆 Passed (${myProgress.quiz_score_last || 100}%)${facText}</span>`;
            isCompleted = true;
        } else if (evStatus === "needs_revision") {
            progressBadge = `<span class="badge badge-danger" style="font-size:0.7rem;">↩ Revision Needed (${subToolsCount}/${reqToolsCount} Tools)</span>`;
            isInProgress = true;
        } else if (quizUnlocked) {
            progressBadge = `<span class="badge badge-warning" style="font-size:0.7rem;">🔓 All ${reqToolsCount}/${reqToolsCount} Tools Accepted · Exam Open</span>`;
            isInProgress = true;
        } else if (subToolsCount > 0) {
            progressBadge = `<span class="badge badge-info" style="font-size:0.7rem;">🧪 Tool Proofs: ${subToolsCount}/${reqToolsCount}</span>`;
            isInProgress = true;
        } else if (myProgress.status === "in_progress") {
            progressBadge = `<span class="badge badge-info" style="font-size:0.7rem;">⚡ Studying (${myProgress.progress_percent || 0}%)</span>`;
            isInProgress = true;
        }
    }

    const stageColors = {
        "Beginner": "#16a34a",
        "Intermediate": "#2563eb",
        "Advanced": "#9333ea",
        "Industry-Ready": "#d97706"
    };
    const stageIcons = {
        "Beginner": "🌱",
        "Intermediate": "⚡",
        "Advanced": "🚀",
        "Industry-Ready": "🏆"
    };
    const stage = m.stage || "Beginner";
    const stageColor = stageColors[stage] || "#2563eb";
    const stageIcon = stageIcons[stage] || "⚡";

    // 1. Role Skills Section
    const roleSkillsSection = roleSkills.length > 0 ? `
        <div style="margin-bottom:0.75rem;">
            <strong style="color:var(--text-main); font-size:0.78rem; text-transform:uppercase; display:block; margin-bottom:0.35rem;">
                🎯 Industry-Ready Role Skills:
            </strong>
            <div style="display:flex; flex-wrap:wrap; gap:0.35rem;">
                ${roleSkills.map(s => `
                    <span style="background:#e0e7ff; color:#3730a3; font-size:0.74rem; font-weight:600; padding:2px 8px; border-radius:12px; border:1px solid #c7d2fe;">
                        ⚡ ${s}
                    </span>
                `).join("")}
            </div>
        </div>
    ` : '';

    // 2. Mandatory AI Tools Stack
    const aiToolsSection = aiTools.length > 0 ? `
        <div style="margin-bottom:0.75rem; background:#f5f3ff; border:1px solid #ddd6fe; border-radius:6px; padding:0.65rem;">
            <strong style="color:#5b21b6; font-size:0.78rem; text-transform:uppercase; display:block; margin-bottom:0.45rem;">
                🤖 Mandatory AI Tools Stack:
            </strong>
            <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(210px, 1fr)); gap:0.45rem;">
                ${aiTools.map(t => `
                    <div style="background:white; border:1px solid #c4b5fd; border-radius:6px; padding:0.45rem 0.6rem; font-size:0.78rem;">
                        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.2rem;">
                            <a href="${t.url}" target="_blank" rel="noopener" style="color:#6d28d9; font-weight:700; text-decoration:none;">🔗 ${t.name}</a>
                            <span style="font-size:0.65rem; background:#ede9fe; color:#6d28d9; padding:1px 5px; border-radius:4px; font-weight:600;">${t.tier || 'AI Tool'}</span>
                        </div>
                        <div style="color:#64748b; font-size:0.72rem; line-height:1.3;">${t.purpose}</div>
                    </div>
                `).join("")}
            </div>
        </div>
    ` : '';

    // 3. Accredited & Curated Courses (NPTEL, SWAYAM, Microsoft Learn, Coursera, etc.)
    const coursesSection = curatedCourses.length > 0 ? `
        <div style="margin-bottom:0.75rem; background:#f0fdf4; border:1px solid #bbf7d0; border-radius:6px; padding:0.6rem;">
            <strong style="color:#166534; font-size:0.78rem; text-transform:uppercase; display:block; margin-bottom:0.4rem;">
                🏛️ Curated Learning Resources (NPTEL, SWAYAM, Microsoft Learn, Docs):
            </strong>
            <ul style="margin:0; padding-left:1.1rem; font-size:0.8rem; line-height:1.5;">
                ${curatedCourses.map(c => `
                    <li style="margin-bottom:0.25rem;">
                        <a href="${c.url}" target="_blank" rel="noopener" style="color:#15803d; text-decoration:none; font-weight:600;">${c.title}</a>
                        <span class="badge badge-success" style="font-size:0.65rem; margin-left:0.3rem;">${c.platform}</span>
                    </li>
                `).join("")}
            </ul>
        </div>
    ` : '';

    // 4. Resource Links
    const resourceSection = resourceLinks.length > 0 ? `
        <div style="margin-bottom:0.75rem; background:#f0f7ff; border:1px solid #c0dbff; border-radius:6px; padding:0.6rem;">
            <strong style="color:#1a56a0; font-size:0.78rem; text-transform:uppercase; display:block; margin-bottom:0.4rem;">
                📚 Reference Documentation &amp; Tutorials:
            </strong>
            <ul style="margin:0; padding-left:1.1rem; font-size:0.8rem;">
                ${resourceLinks.map(r => `
                    <li style="margin-bottom:0.25rem;">
                        <a href="${r.url}" target="_blank" rel="noopener" style="color:#1a56a0; text-decoration:none; font-weight:500;">${r.title}</a>
                        <span style="color:#888; font-size:0.72rem;"> — ${r.source}</span>
                    </li>
                `).join("")}
            </ul>
        </div>
    ` : '';

    const steps = (m.exercise_instructions || '').split('\n\n').map(step => {
        const linked = step.replace(/(https?:\/\/[^\s\)]+)/g, '<a href="$1" target="_blank" rel="noopener" style="color:#1a56a0; word-break:break-all;">$1</a>');
    return `<p style="margin:0.3rem 0;">${linked}</p>`;
    }).join('');

    const outcomes = (m.learning_outcomes || '').split(/\d+\.\s+/).filter(Boolean).map(o =>
        `<li style="margin-bottom:0.2rem;">${o.trim()}</li>`
    ).join('');

    const is20Pathway = Boolean(m.roadmap?.guided_course?.is_20_practicals_pathway);
    const isAccOpen = Boolean(window._openTrackModuleIds && window._openTrackModuleIds[accKey]);

    return `
        <details class="module-accordion" data-mod-id="${m.id}" data-acc-key="${accKey}" ${isAccOpen ? 'open' : ''} ontoggle="window._openTrackModuleIds = window._openTrackModuleIds || {}; window._openTrackModuleIds['${accKey}'] = this.open;" style="margin-bottom:0.6rem; border:1px solid var(--border-color); border-radius:var(--radius-sm); padding:0.6rem; background:var(--bg-secondary);">
            <summary style="font-weight:600; font-size:0.85rem; cursor:pointer; color:var(--text-main); display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.4rem;">
                <span style="display:flex; align-items:center; gap:0.5rem; flex-wrap:wrap;">
                    <span style="background:${stageColor}; color:white; font-size:0.7rem; padding:2px 8px; border-radius:10px; font-weight:600;">
                        ${stageIcon} ${stage}
                    </span>
                    <span style="background:#e0f2fe; color:#0369a1; border:1px solid #bae6fd; font-size:0.7rem; padding:2px 8px; border-radius:10px; font-weight:700;">
                        📅 ${m.semester_label || `Semester ${m.target_semester || (m.display_order ? m.display_order + 1 : 2)}`}
                    </span>
                    <strong>${m.code}:</strong> ${m.title}
                </span>
                <span style="display:flex; align-items:center; gap:0.4rem; margin-left:auto;">
                    ${progressBadge}
                    <span class="badge badge-info" style="font-size:0.7rem;">Explore &darr;</span>
                </span>
            </summary>
            <div style="margin-top:0.6rem; padding-top:0.6rem; border-top:1px solid var(--border-color); font-size:0.85rem;">
                <p style="color:var(--text-muted); margin-bottom:0.5rem;">${m.description}</p>

                <!-- Concise Pathway Info Bar -->
                <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:6px; padding:0.45rem 0.75rem; margin-bottom:0.65rem; font-size:0.79rem; display:flex; flex-wrap:wrap; gap:0.75rem; align-items:center;">
                    <span><strong>📅 Semester:</strong> <span style="font-weight:700; color:#0369a1;">${m.semester_label || `Semester ${m.target_semester || 2}`}</span></span>
                    <span><strong>⏱️ Study Time:</strong> <span style="color:#0369a1;">${escHtml(m.roadmap?.estimated_time || m.estimated_duration || '~14 Hours')}</span></span>
                    <span><strong>🎯 Level:</strong> <span style="font-weight:600; color:${stageColor};">${stageIcon} ${stage}</span></span>
                </div>

                ${!is20Pathway ? roleSkillsSection : ''}
                ${!is20Pathway ? aiToolsSection : ''}

                ${renderComprehensiveModuleRoadmap(m, myProgress)}

                ${myProgress?.faculty_feedback ? `
                    <div style="background:${evStatus === 'needs_revision' ? '#fef2f2' : '#f0fdf4'}; border:1px solid ${evStatus === 'needs_revision' ? '#fecaca' : '#86efac'}; border-radius:6px; padding:0.55rem 0.75rem; margin:0.6rem 0; font-size:0.8rem;">
                        <strong>👨‍🏫 Faculty Audit Feedback:</strong> ${escHtml(myProgress.faculty_feedback)}
                    </div>
                ` : ""}

                ${is20Pathway ? `
                    <details style="margin-top:0.65rem; background:#fafbfd; border:1px solid var(--border-color); border-radius:6px; padding:0.5rem 0.75rem;">
                        <summary style="cursor:pointer; font-size:0.78rem; font-weight:700; color:var(--text-muted);">View Anchor Tools, Role Skills &amp; Reference Courses</summary>
                        <div style="margin-top:0.6rem;">
                            ${roleSkillsSection}
                            ${aiToolsSection}
                            <div style="margin-bottom:0.5rem;">
                                <strong style="color:var(--text-main); font-size:0.78rem; text-transform:uppercase;">Anchor Proof Requirements:</strong>
                                <div style="color:var(--text-muted); padding:0.35rem 0;">${m.evidence_requirements || 'Link to repository, dataset, or design artifact.'}</div>
                            </div>
                            ${coursesSection}
                            ${resourceSection}
                        </div>
                    </details>
                ` : `
                    <div style="margin-bottom:0.5rem;">
                        <strong style="color:var(--text-main); font-size:0.78rem; text-transform:uppercase;">Evidence Requirements:</strong>
                        <div style="color:var(--text-muted); padding:0.4rem 0;">${m.evidence_requirements || 'Link to repository, dataset, or design artifact.'}</div>
                    </div>
                    ${coursesSection}
                    ${resourceSection}
                `}

                <div style="display:flex; gap:0.5rem; flex-wrap:wrap; margin-top:0.75rem; align-items:center; padding-top:0.6rem; border-top:1px solid #e2e8f0;">
                    ${!isInProgress && !isCompleted ? `
                        <button class="btn btn-outline btn-sm" onclick="markModuleStatus('${m.id}', '${m.code}', 'in_progress')">⚡ Start Learning Lab</button>
                    ` : ""}
                    <button class="btn ${quizUnlocked || isCompleted ? 'btn-outline' : 'btn-primary'} btn-sm" onclick="openModuleEvidenceModal('${m.id}')">
                        🧪 ${quizUnlocked ? `All ${reqToolsCount}/${reqToolsCount} Tool Proofs Submitted` : (evStatus === 'needs_revision' ? 'Resubmit Tool Proof (Revision Needed)' : `Step 2: Submit Tool Proofs (${subToolsCount}/${reqToolsCount})`)}
                    </button>
                    ${isCompleted ? `
                        <button class="btn btn-outline btn-sm" style="color:#166534; border-color:#86efac;" onclick="openCompetencyQuiz('${m.id}', '${m.code}', '${escHtml(m.title)}')">
                            🏆 Exam Passed (${myProgress?.quiz_score_last || 100}%) &middot; Retake/Review
                        </button>
                    ` : (quizUnlocked ? (cooldownSec > 0 ? `
                        <button class="btn btn-outline btn-sm" style="color:#b45309; border-color:#fcd34d;" onclick="openCompetencyQuiz('${m.id}', '${m.code}', '${escHtml(m.title)}')">
                            ⏳ Retake Cooldown (${formatCooldownDuration(cooldownSec)})
                        </button>
                    ` : `
                        <button class="btn btn-primary btn-sm" style="background:#7c3aed; border-color:#7c3aed;" onclick="openCompetencyQuiz('${m.id}', '${m.code}', '${escHtml(m.title)}')">
                            🎯 Step 3: Take Comprehensive Exam (&ge;80%)
                        </button>
                    `) : `
                        <button class="btn btn-outline btn-sm" style="color:#64748b; border-color:#cbd5e1;" onclick="openCompetencyQuiz('${m.id}', '${m.code}', '${escHtml(m.title)}')" title="Submit proof for all module tools first to unlock the exam">
                            🔒 Exam Locked (${subToolsCount}/${reqToolsCount} Tools Done)
                        </button>
                    `)}
                </div>
            </div>
        </details>
    `;
}

// ═════════════════════════════════════════════════════════════════════════════
// CURRICULUM ADMINISTRATIVE INTERFACE CONTROLLERS
// ═════════════════════════════════════════════════════════════════════════════

let currentAdminModulesList = [];

function openCurriculumAdminModal() {
    showModal("curriculumAdminModal");
    loadAdminTrackModules();
}

function loadAdminTrackModules() {
    const trackId = document.getElementById("adminTrackSelect").value;
    const container = document.getElementById("adminModulesListContainer");
    container.innerHTML = "Loading modules for selected track...";

    fetch(`/api/v1/tracks/${trackId}`)
        .then(r => r.json())
        .then(res => {
            const track = res.data;
            currentAdminModulesList = track.modules || [];
            if (currentAdminModulesList.length === 0) {
                container.innerHTML = "<p style='color:var(--text-muted);'>No modules found for this track.</p>";
                return;
            }

            container.innerHTML = `
                <table style="width:100%; border-collapse:collapse; font-size:0.83rem; margin-top:0.5rem;">
                    <thead>
                        <tr style="background:#f1f5f9; text-align:left; border-bottom:2px solid #cbd5e1;">
                            <th style="padding:0.5rem;">Order</th>
                            <th style="padding:0.5rem;">Code</th>
                            <th style="padding:0.5rem;">Title</th>
                            <th style="padding:0.5rem;">Stage</th>
                            <th style="padding:0.5rem;">Duration</th>
                            <th style="padding:0.5rem;">Skills</th>
                            <th style="padding:0.5rem;">AI Tools</th>
                            <th style="padding:0.5rem; text-align:right;">Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${currentAdminModulesList.map(m => `
                            <tr style="border-bottom:1px solid #e2e8f0;">
                                <td style="padding:0.5rem; font-weight:600;">${m.display_order}</td>
                                <td style="padding:0.5rem;"><span class="badge badge-info">${m.code}</span></td>
                                <td style="padding:0.5rem; font-weight:600; color:#0f172a;">${m.title}</td>
                                <td style="padding:0.5rem;"><span class="badge badge-success">${m.stage}</span></td>
                                <td style="padding:0.5rem; color:#64748b;">${m.estimated_duration || '8-12h'}</td>
                                <td style="padding:0.5rem; color:#4338ca; font-weight:600;">${(m.role_skills || []).length} skills</td>
                                <td style="padding:0.5rem; color:#6d28d9; font-weight:600;">${(m.ai_tools || []).length} tools</td>
                                <td style="padding:0.5rem; text-align:right;">
                                    <button class="btn btn-outline btn-sm" onclick="editAdminModule('${m.id}')" style="padding:2px 8px; font-size:0.75rem;">Edit</button>
                                    <button class="btn btn-outline btn-sm" onclick="archiveAdminModule('${m.id}')" style="padding:2px 8px; font-size:0.75rem; color:#dc2626; border-color:#fca5a5;">Archive</button>
                                </td>
                            </tr>
                        `).join("")}
                    </tbody>
                </table>
            `;
        })
        .catch(err => {
            container.innerHTML = `<p style="color:#dc2626;">Error loading modules: ${err}</p>`;
        });
}

function showAddModuleForm() {
    document.getElementById("adminModuleFormTitle").textContent = "Add New Module to Track";
    document.getElementById("adminModId").value = "";
    document.getElementById("adminModCode").value = "";
    document.getElementById("adminModTitle").value = "";
    document.getElementById("adminModStage").value = "Beginner";
    document.getElementById("adminModDuration").value = "8-12 Hours (Self-paced)";
    document.getElementById("adminModPrereq").value = "None — Open to all semesters and skill levels";
    document.getElementById("adminModDesc").value = "";
    document.getElementById("adminModOutcomes").value = "";
    document.getElementById("adminModExercise").value = "";
    document.getElementById("adminModEvidence").value = "";
    document.getElementById("adminModRoleSkills").value = "";
    document.getElementById("adminModAiTools").value = "[]";
    document.getElementById("adminModuleFormContainer").style.display = "block";
}

function editAdminModule(modId) {
    const mod = currentAdminModulesList.find(m => m.id === modId);
    if (!mod) return;

    document.getElementById("adminModuleFormTitle").textContent = `Edit Module: [${mod.code}] ${mod.title}`;
    document.getElementById("adminModId").value = mod.id;
    document.getElementById("adminModCode").value = mod.code;
    document.getElementById("adminModTitle").value = mod.title;
    document.getElementById("adminModStage").value = mod.stage || "Beginner";
    document.getElementById("adminModDuration").value = mod.estimated_duration || "8-12 Hours (Self-paced)";
    document.getElementById("adminModPrereq").value = mod.prerequisites || "None — Open to all semesters and skill levels";
    document.getElementById("adminModDesc").value = mod.description || "";
    document.getElementById("adminModOutcomes").value = mod.learning_outcomes || "";
    document.getElementById("adminModExercise").value = mod.exercise_instructions || "";
    document.getElementById("adminModEvidence").value = mod.evidence_requirements || "";
    document.getElementById("adminModRoleSkills").value = (mod.role_skills || []).join(", ");
    document.getElementById("adminModAiTools").value = JSON.stringify(mod.ai_tools || [], null, 2);
    document.getElementById("adminModuleFormContainer").style.display = "block";
}

function hideAdminModuleForm() {
    document.getElementById("adminModuleFormContainer").style.display = "none";
}

function saveAdminModule() {
    const modId = document.getElementById("adminModId").value;
    const trackId = document.getElementById("adminTrackSelect").value;

    const skillsRaw = document.getElementById("adminModRoleSkills").value.trim();
    const roleSkills = skillsRaw ? skillsRaw.split(/[\n,]+/).map(s => s.trim()).filter(Boolean) : [];

    let aiTools = [];
    try {
        const toolsRaw = document.getElementById("adminModAiTools").value.trim();
        if (toolsRaw) aiTools = JSON.parse(toolsRaw);
    } catch (e) {
        alert("Invalid JSON format for Mandatory AI Tools: " + e.message);
        return;
    }

    const payload = {
        code: document.getElementById("adminModCode").value.trim(),
        title: document.getElementById("adminModTitle").value.trim(),
        stage: document.getElementById("adminModStage").value,
        estimated_duration: document.getElementById("adminModDuration").value.trim(),
        prerequisites: document.getElementById("adminModPrereq").value.trim(),
        description: document.getElementById("adminModDesc").value.trim(),
        learning_outcomes: document.getElementById("adminModOutcomes").value.trim(),
        exercise_instructions: document.getElementById("adminModExercise").value.trim(),
        evidence_requirements: document.getElementById("adminModEvidence").value.trim(),
        role_skills: roleSkills,
        ai_tools: aiTools
    };

    if (!payload.code || !payload.title || !payload.description) {
        alert("Module Code, Title, and Description are required!");
        return;
    }

    const url = modId ? `/api/v1/tracks/modules/${modId}` : `/api/v1/tracks/${trackId}/modules`;
    const method = modId ? "PUT" : "POST";

    fetch(url, {
        method: method,
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify(payload)
    })
    .then(r => {
        if (!r.ok) return r.json().then(j => { throw new Error(j.detail || "Request failed"); });
        return r.json();
    })
    .then(res => {
        alert(res.message || "Module saved successfully!");
        hideAdminModuleForm();
        loadAdminTrackModules();
        loadTracks();
    })
    .catch(err => {
        alert("Failed to save module: " + err.message);
    });
}

function archiveAdminModule(modId) {
    if (!confirm("Are you sure you want to archive this module?")) return;

    fetch(`/api/v1/tracks/modules/${modId}`, {
        method: "DELETE",
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => {
        if (!r.ok) return r.json().then(j => { throw new Error(j.detail || "Request failed"); });
        return r.json();
    })
    .then(res => {
        alert(res.message || "Module archived successfully!");
        loadAdminTrackModules();
        loadTracks();
    })
    .catch(err => {
        alert("Failed to archive module: " + err.message);
    });
}

function markModuleStatus(modId, modCode, status) {
    if (status === "completed") {
        alert("Direct one-click completion is disabled. Complete the guided lab phases, submit AI Tool Proof-of-Work, and pass the Competency Exam (>=83%).");
        return;
    }
    fetch(`/api/v1/tracks/modules/${modId}/progress`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({
            status: status,
            progress_percent: 15
        })
    })
    .then(async r => {
        const res = await r.json();
        if (!r.ok) throw new Error(res.detail || "Unable to update progress");
        return res;
    })
    .then(() => {
        loadTracks();
        loadTrackJourney();
    })
    .catch(err => alert(err.message || "Error updating module progress"));
}

let currentEvidenceModuleId = null;
let currentEvidenceToolGate = null;

function renderEvidenceToolHint() {
    const mod = window._moduleCatalogMap[currentEvidenceModuleId];
    const hintBox = document.getElementById("evToolExampleHintBox");
    if (!mod || !hintBox) return;
    const selVal = document.getElementById("evToolSelect").value;
    const examples = mod.roadmap?.tool_usage_examples || [];
    const ex = examples.find(e => (e.tool_name || "").toLowerCase() === selVal.toLowerCase());
    if (!ex) {
        hintBox.style.display = "none";
        return;
    }
    hintBox.style.display = "block";
    hintBox.innerHTML = `
        <strong>💡 Worked Example for ${escHtml(ex.tool_name)}:</strong> ${escHtml(ex.scenario || '')}
        <pre style="background:#0f172a; color:#e2e8f0; padding:0.4rem 0.55rem; border-radius:4px; font-size:0.72rem; white-space:pre-wrap; margin:4px 0;">${escHtml(ex.example_prompt_or_command || '')}</pre>
        <div style="color:#991b1b;"><strong>Pitfall to Catch:</strong> ${escHtml(ex.pitfall_to_avoid || '')}</div>
    `;
}

function selectToolInEvidenceModal(toolName) {
    const sel = document.getElementById("evToolSelect");
    if (!sel) return;
    for (let i = 0; i < sel.options.length; i++) {
        if (sel.options[i].value.toLowerCase() === (toolName || "").toLowerCase()) {
            sel.selectedIndex = i;
            break;
        }
    }
    onEvidenceToolSelectChange();
}

function renderEvidenceToolMatrix(gate) {
    const box = document.getElementById("evToolMatrixBox");
    if (!box) return;
    if (!gate || !Array.isArray(gate.per_tool_statuses) || gate.per_tool_statuses.length === 0) {
        box.style.display = "none";
        return;
    }
    box.style.display = "block";
    const pct = Math.round((gate.submitted_tools_count / Math.max(gate.required_tools_count, 1)) * 100);
    box.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.45rem;">
            <strong style="color:#0f172a; font-size:0.82rem;">📋 Module Tool Proof Gate (${gate.submitted_tools_count}/${gate.required_tools_count} Tools Accepted — ${pct}%)</strong>
            <span class="badge ${gate.all_tools_submitted ? 'badge-success' : 'badge-warning'}" style="font-size:0.7rem;">
                ${gate.all_tools_submitted ? '🔓 All Tools Done · Exam Unlocked' : `🔒 ${gate.missing_tools.length + gate.needs_revision_tools.length} Tool(s) Remaining`}
            </span>
        </div>
        <div style="display:flex; gap:0.35rem; flex-wrap:wrap;">
            ${gate.per_tool_statuses.map(pt => {
                const bg = pt.status === 'faculty_verified' ? '#dcfce7' : (pt.status === 'submitted' ? '#dbeafe' : (pt.status === 'needs_revision' ? '#fee2e2' : '#ffffff'));
                const border = pt.status === 'faculty_verified' ? '#86efac' : (pt.status === 'submitted' ? '#93c5fd' : (pt.status === 'needs_revision' ? '#fca5a5' : '#cbd5e1'));
                const icon = pt.status === 'faculty_verified' ? '✅' : (pt.status === 'submitted' ? '✓' : (pt.status === 'needs_revision' ? '↩' : '⬜'));
    return `<button type="button" onclick="selectToolInEvidenceModal('${escHtml(pt.tool_name)}')" style="cursor:pointer; background:${bg}; border:1px solid ${border}; border-radius:6px; padding:3px 8px; font-size:0.73rem; font-weight:600; color:#0f172a;">${icon} ${escHtml(pt.tool_name)}${pt.evidence_score ? ` (${pt.evidence_score})` : ''}</button>`;
            }).join("")}
        </div>
    `;
}

function openModuleEvidenceModal(moduleId, preferredToolName = null) {
    const mod = window._moduleCatalogMap[moduleId];
    if (!mod) {
        fetch(`/api/v1/tracks`)
            .then(r => r.json())
            .then(res => {
                (res.data || []).forEach(t => (t.modules || []).forEach(m => { window._moduleCatalogMap[m.id] = m; }));
                if (window._moduleCatalogMap[moduleId]) openModuleEvidenceModal(moduleId, preferredToolName);
            });
        return;
    }
    currentEvidenceModuleId = moduleId;
    const modCode = mod.code || moduleId;
    const modTitle = mod.title || "Applied Module";
    const toolsList = Array.isArray(mod.ai_tools) ? mod.ai_tools : [];

    document.getElementById("evModalTitle").textContent = `🧪 AI Tool Lab Proof-of-Work: ${modCode}`;
    document.getElementById("evModalSubtitle").textContent = `${modTitle} — Submit Proof for ALL ${toolsList.length} Tools (>=60/100 each) to unlock the Comprehensive Exam`;

    const toolSelect = document.getElementById("evToolSelect");
    const customInput = document.getElementById("evToolCustomInput");
    customInput.style.display = "none";
    customInput.value = "";

    const recBox = document.getElementById("evRecommendedToolsBox");
    if (toolsList.length > 0) {
        recBox.innerHTML = `
            <strong>🤖 Required Module AI Tools (${toolsList.length} Total) for ${escHtml(modCode)}:</strong>
            <div style="display:flex; gap:0.4rem; flex-wrap:wrap; margin-top:4px;">
                ${toolsList.map(t => `<span style="background:white; border:1px solid #c4b5fd; padding:1px 7px; border-radius:4px; font-size:0.74rem;">${escHtml(t.name)} <span style="color:#6d28d9;">(${escHtml(t.tier || 'AI Tool')})</span></span>`).join("")}
            </div>
        `;
        toolSelect.innerHTML = toolsList.map(t => `<option value="${escHtml(t.name)}">${escHtml(t.name)} — ${escHtml(t.tier || 'Tool')}</option>`).join("");
    } else {
        recBox.innerHTML = `<strong>🤖 Recommended AI Tool:</strong> Any approved Track tool applied cleanly in your lab.`;
        toolSelect.innerHTML = `<option value="Cursor / GitHub Copilot">Cursor / GitHub Copilot</option><option value="__other__">Other Approved AI Tool...</option>`;
    }

    const prog = studentModulesProgressMap[moduleId];
    document.getElementById("evArtifactUrlInput").value = prog?.evidence_url || "";
    document.getElementById("evPromptLogInput").value = "";
    document.getElementById("evBugCaughtInput").value = "";
    document.getElementById("evOutputSnippetInput").value = "";
    document.getElementById("evReflectionInput").value = "";
    document.getElementById("evHoursInput").value = "1.0";

    const urlInput = document.getElementById("evArtifactUrlInput");
    const outInput = document.getElementById("evOutputSnippetInput");
    const tid = mod.track_id || "trk-01";
    if (tid === "trk-05") {
        if (urlInput) urlInput.placeholder = "https://drive.google.com/file/d/... or Google Sheet / Docs / Gamma share link";
        if (outInput) outInput.placeholder = "Paste verified metrics e.g.: CAC Rs 420, LTV Rs 3800, 3 DPDP consent checks passed";
    } else if (tid === "trk-06") {
        if (urlInput) urlInput.placeholder = "https://www.figma.com/file/... or Google Drive folder / Behance WIP link";
        if (outInput) outInput.placeholder = "Paste check proof e.g.: Contrast ratio 7.2:1 WCAG AA, export size 1.4 MB GLB, -14 LUFS";
    } else if (tid === "trk-04") {
        if (urlInput) urlInput.placeholder = "https://colab.research.google.com/drive/... or Google Drive STEP/CAD/Colab link";
        if (outInput) outInput.placeholder = "Paste computed check e.g.: max deflection 0.42 mm < 1.0 mm, convergence 0.002";
    } else {
        if (urlInput) urlInput.placeholder = "https://colab.research.google.com/drive/... or https://github.com/your-handle/repo";
        if (outInput) outInput.placeholder = "Paste test/terminal result e.g.: pytest -v (4 passed, 0 failed) or output screenshot note";
    }

    const sampleBox = document.getElementById("evSampleProofBox");
    if (sampleBox) sampleBox.style.display = "none";
    document.getElementById("evAuditResultBox").style.display = "none";
    const pfBox = document.getElementById("evPreflightBox");
    if (pfBox) pfBox.style.display = "none";
    document.getElementById("evSubmitBtn").style.display = "inline-block";

    const box = document.getElementById("evToolMatrixBox");
    if (box) box.innerHTML = "Loading per-tool checklist...";
    showModal("moduleEvidenceModal");

    fetch(`/api/v1/assessments/modules/${moduleId}/tool-evidences`, {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        const gate = res.data || null;
        currentEvidenceToolGate = gate;
        renderEvidenceToolMatrix(gate);
        if (preferredToolName) {
            selectToolInEvidenceModal(preferredToolName);
        } else if (gate?.needs_revision_tools?.length) {
            selectToolInEvidenceModal(gate.needs_revision_tools[0]);
        } else if (gate?.missing_tools?.length) {
            selectToolInEvidenceModal(gate.missing_tools[0]);
        } else {
            renderEvidenceToolHint();
        }
    })
    .catch(() => renderEvidenceToolHint());
}

function onEvidenceToolSelectChange() {
    const sel = document.getElementById("evToolSelect");
    const customInput = document.getElementById("evToolCustomInput");
    customInput.style.display = sel.value === "__other__" ? "block" : "none";
    renderEvidenceToolHint();
}

function submitModuleEvidenceForm() {
    if (!currentEvidenceModuleId) return;
    const selVal = document.getElementById("evToolSelect").value;
    const toolUsed = selVal === "__other__" ? document.getElementById("evToolCustomInput").value.trim() : selVal;
    const artifactUrl = document.getElementById("evArtifactUrlInput").value.trim();
    const promptLog = document.getElementById("evPromptLogInput").value.trim();
    const bugCaught = document.getElementById("evBugCaughtInput").value.trim();
    const outputSnippet = document.getElementById("evOutputSnippetInput").value.trim();
    const reflection = document.getElementById("evReflectionInput").value.trim();
    const hoursSpent = parseFloat(document.getElementById("evHoursInput").value) || 0;

    const auditBox = document.getElementById("evAuditResultBox");
    auditBox.style.display = "block";
    auditBox.style.background = "#eff6ff";
    auditBox.style.border = "1px solid #bfdbfe";
    auditBox.innerHTML = "🔍 Running automated Proof-of-Work & secrets integrity audit...";

    fetch(`/api/v1/assessments/modules/${currentEvidenceModuleId}/submit-evidence`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({
            tool_used: toolUsed,
            artifact_url: artifactUrl,
            prompt_log: promptLog,
            bug_caught_and_fixed: bugCaught,
            output_snippet: outputSnippet,
            reflection: reflection,
            hours_spent: hoursSpent
        })
    })
    .then(async r => {
        const res = await r.json();
        if (!r.ok) {
            const detail = res.detail;
            const msg = typeof detail === "string" ? detail : (detail?.message || "Submission failed validation");
            const audit = typeof detail === "object" ? detail?.audit : null;
            auditBox.style.background = "#fef2f2";
            auditBox.style.border = "1px solid #fecaca";
            auditBox.innerHTML = `
                <strong style="color:#b91c1c;">❌ Proof-of-Work Needs Improvement</strong>
                <div style="color:#991b1b; margin-top:4px; font-size:0.8rem;">${escHtml(msg)}</div>
                ${audit?.checks ? `
                    <div style="margin-top:6px; display:flex; flex-direction:column; gap:3px;">
                        ${audit.checks.map(c => `<div style="font-size:0.75rem; color:${c.status === 'pass' ? '#166534' : '#991b1b'};">${c.status === 'pass' ? '✓' : '✗'} <strong>${escHtml(c.name)}</strong> (${c.score}/${c.max}): ${escHtml(c.detail)}</div>`).join("")}
                    </div>
                ` : ""}
            `;
            return;
        }

        const d = res.data;
        const mod = window._moduleCatalogMap[currentEvidenceModuleId];
        const gate = d.tool_evidence_progress;
        currentEvidenceToolGate = gate;
        renderEvidenceToolMatrix(gate);

        auditBox.style.background = "#f0fdf4";
        auditBox.style.border = "1px solid #86efac";
        const nextMissing = gate?.missing_tools?.[0] || gate?.needs_revision_tools?.[0] || null;
        auditBox.innerHTML = `
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                <strong style="color:#15803d;">
                    ${d.quiz_unlocked
                        ? `✅ All ${gate?.required_tools_count || ''} Tool Proofs Accepted! Exam Unlocked`
                        : `✅ Proof for ${escHtml(d.tool_used)} Accepted (${d.evidence_score}/100) · ${gate?.submitted_tools_count || 1}/${gate?.required_tools_count || '?'} Tools Done`}
                </strong>
                ${d.quiz_unlocked ? `
                    <button class="btn btn-primary btn-sm" style="background:#7c3aed; border-color:#7c3aed;" onclick="closeModal('moduleEvidenceModal'); openCompetencyQuiz('${d.module_id}', '${escHtml(d.module_code)}', '${escHtml(mod?.title || '')}')">
                        🎯 Launch Comprehensive Exam Now
                    </button>
                ` : (nextMissing ? `
                    <button class="btn btn-primary btn-sm" onclick="selectToolInEvidenceModal('${escHtml(nextMissing)}'); document.getElementById('evPromptLogInput').value=''; document.getElementById('evBugCaughtInput').value=''; document.getElementById('evOutputSnippetInput').value=''; document.getElementById('evReflectionInput').value='';">
                        ➡️ Next Missing Tool: ${escHtml(nextMissing)}
                    </button>
                ` : '')}
            </div>
            <div style="color:#166534; font-size:0.78rem; margin-top:4px;">${escHtml(res.message || d.faculty_review_note)}</div>
            <div style="margin-top:6px; display:flex; flex-direction:column; gap:2px;">
                ${(d.audit?.checks || []).map(c => `<div style="font-size:0.74rem; color:#166534;">✓ <strong>${escHtml(c.name)}</strong> (${c.score}/${c.max}): ${escHtml(c.detail)}</div>`).join("")}
            </div>
        `;
        if (d.quiz_unlocked) {
            document.getElementById("evSubmitBtn").style.display = "none";
        }
        loadTrackJourney();
        loadTracks();
        loadSkillPassport();
    })
    .catch(err => {
        auditBox.style.background = "#fef2f2";
        auditBox.style.border = "1px solid #fecaca";
        auditBox.innerHTML = `<strong style="color:#b91c1c;">Network error submitting evidence:</strong> ${escHtml(err.message || err)}`;
    });
}

function submitModuleEvidence(moduleId, moduleCode, moduleTitle) {
    openModuleEvidenceModal(moduleId);
}

function filterTracks() {
    const q = document.getElementById("trackSearchInput")?.value.toLowerCase().trim() || "";
    const selectedStage = document.getElementById("trackStageFilter")?.value || "";
    const selectedSemester = document.getElementById("trackSemesterFilter")?.value || "";

    const cards = document.querySelectorAll("#tracksList .card");
    cards.forEach(card => {
        const text = card.textContent.toLowerCase();
        const matchesQuery = !q || text.includes(q);

        let matchesStage = true;
        if (selectedStage) {
            matchesStage = text.includes(selectedStage.toLowerCase());
        }

        let matchesSemester = true;
        if (selectedSemester) {
            matchesSemester = text.includes("semester " + selectedSemester) || text.includes("sem " + selectedSemester);
        }

        if (matchesQuery && matchesStage && matchesSemester) {
            card.style.display = "flex";
            card.querySelectorAll("details").forEach(d => {
                const dText = d.textContent.toLowerCase();
                const dMatchQ = !q || dText.includes(q);
                const dMatchS = !selectedStage || dText.includes(selectedStage.toLowerCase());
                const dMatchSem = !selectedSemester || (dText.includes("semester " + selectedSemester) || dText.includes("sem " + selectedSemester));
                if (dMatchQ && dMatchS && dMatchSem) {
                    if (q || selectedStage || selectedSemester) d.open = true;
                    d.style.display = "block";
                } else if ((selectedStage || selectedSemester) && (!dMatchS || !dMatchSem)) {
                    d.style.display = "none";
                }
            });
        } else {
            card.style.display = "none";
        }
    });
}

// 2. Tools View (Grouped by Track, Subtopics, Course Outcomes & Learning Resources)
function loadTools() {
    const cat = document.getElementById("toolCategoryFilter")?.value || "";
    const track = document.getElementById("toolTrackFilter")?.value || "";
    let url = "/api/v1/tools";
    const params = [];
    if (cat) params.push(`category=${encodeURIComponent(cat)}`);
    if (track) params.push(`track_id=${encodeURIComponent(track)}`);
    if (params.length) url += `?${params.join("&")}`;

    fetch(url)
        .then(r => r.json())
        .then(res => {
            const container = document.getElementById("toolsGroupedContainer");
            if (!container) return;
            container.innerHTML = "";
            const countBadge = document.getElementById("toolCountBadge");
            if (countBadge) {
                countBadge.textContent = `${res.data.length} Tools Available`;
            }

            if (res.data.length === 0) {
                container.innerHTML = `
                    <div style="text-align:center; padding:3rem; background:white; border-radius:var(--radius-md); border:1px solid var(--border-color);">
                        <h3>No tools match the selected filters</h3>
                        <p style="color:var(--text-muted); margin-top:0.5rem;">Try resetting your Track or Category filter above.</p>
                    </div>
                `;
                return;
            }

            // Define ordered track list
            const trackOrder = [
                { id: "trk-01", name: "AI-assisted Software Development", code: "TRK-SWE", icon: "💻" },
                { id: "trk-02", name: "Data Analytics & Machine Learning", code: "TRK-DAML", icon: "📊" },
                { id: "trk-03", name: "Automation & AI Agents", code: "TRK-AGENTS", icon: "🤖" },
                { id: "trk-04", name: "Engineering & Applied Innovation", code: "TRK-ENG", icon: "⚙️" },
                { id: "trk-05", name: "AI for Entrepreneurship & Business", code: "TRK-BIZ", icon: "💼" },
                { id: "trk-06", name: "AI for Creative Design & Digital Media", code: "TRK-MEDIA", icon: "🎨" },
                { id: "trk-foundation", name: "Universal AI Literacy & Core LLMs", code: "AI-000", icon: "🧭" }
            ];

            // Group tools by track_id
            const groupedByTrack = {};
            res.data.forEach(tool => {
                const trkId = tool.track_id || "trk-foundation";
                if (!groupedByTrack[trkId]) groupedByTrack[trkId] = [];
                groupedByTrack[trkId].push(tool);
            });

            // Render each track block
            trackOrder.forEach(trk => {
                const toolsInTrack = groupedByTrack[trk.id];
                if (!toolsInTrack || toolsInTrack.length === 0) return;

                // Group tools by subtopic within track
                const groupedBySubtopic = {};
                toolsInTrack.forEach(tool => {
                    const sub = tool.subtopic || "Core Specialized Tools";
                    if (!groupedBySubtopic[sub]) groupedBySubtopic[sub] = [];
                    groupedBySubtopic[sub].push(tool);
                });

                const trackSection = document.createElement("section");
                trackSection.className = "track-tool-section";
                trackSection.setAttribute("data-track-id", trk.id);
                trackSection.setAttribute("data-track-name", trk.name.toLowerCase());
                trackSection.style.cssText = "margin-bottom:2.5rem; background:white; border-radius:var(--radius-md); border:1px solid var(--border-color); padding:1.5rem; box-shadow:0 1px 3px rgba(0,0,0,0.05);";

                // Track Section Header
                trackSection.innerHTML = `
                    <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:2px solid var(--primary-light); padding-bottom:0.75rem; margin-bottom:1.25rem;">
                        <div style="display:flex; align-items:center; gap:0.6rem;">
                            <span style="font-size:1.5rem;">${trk.icon}</span>
                            <div>
                                <h3 style="font-size:1.25rem; font-weight:700; color:var(--text-main); margin:0;">
                                    ${trk.name}
                                </h3>
                                <div style="font-size:0.8rem; color:var(--text-muted); margin-top:2px;">
                                    Track Reference: <strong>${trk.code}</strong> · Curated Practical Suite
                                </div>
                            </div>
                        </div>
                        <span class="badge badge-info" style="font-size:0.82rem; padding:6px 12px;">
                            ${toolsInTrack.length} Tool${toolsInTrack.length !== 1 ? 's' : ''}
                        </span>
                    </div>
                `;

                // Render each Subtopic Block
                Object.keys(groupedBySubtopic).forEach(subtopicName => {
                    const subtopicTools = groupedBySubtopic[subtopicName];
                    const firstToolCO = subtopicTools[0]?.course_outcomes || "";

                    const subtopicBlock = document.createElement("div");
                    subtopicBlock.className = "subtopic-tool-block";
                    subtopicBlock.setAttribute("data-subtopic-name", subtopicName.toLowerCase());
                    subtopicBlock.style.cssText = "margin-bottom:1.75rem;";

                    subtopicBlock.innerHTML = `
                        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
                            <h4 style="font-size:1rem; font-weight:600; color:#0369a1; display:flex; align-items:center; gap:0.4rem; margin:0;">
                                <span>📌</span> ${subtopicName}
                            </h4>
                            <span style="font-size:0.75rem; color:var(--text-muted); background:var(--bg-secondary); padding:2px 8px; border-radius:12px;">
                                ${subtopicTools.length} tools
                            </span>
                        </div>

                        ${firstToolCO ? `
                            <div style="background:#f0f9ff; border-left:4px solid #0284c7; padding:0.55rem 0.8rem; border-radius:4px; margin-bottom:1rem; font-size:0.82rem; color:#0c4a6e; line-height:1.45;">
                                <strong>🎯 Course Outcome Alignment:</strong> ${firstToolCO}
                            </div>
                        ` : ''}

                        <div class="grid-3 subtopic-grid">
                            ${subtopicTools.map(tool => renderToolCard(tool)).join("")}
                        </div>
                    `;

                    trackSection.appendChild(subtopicBlock);
                });

                container.appendChild(trackSection);
            });

            // Re-apply realtime search if user typed text
            filterToolsRealtime();
        });
}

function renderToolCard(tool) {
    const docBtn = tool.documentation_url ? 
        `<a href="${tool.documentation_url}" target="_blank" rel="noopener" class="btn btn-outline btn-sm" style="text-decoration:none;">Docs / Site ↗</a>` : "";

    const practiceBox = tool.suggested_practice ? 
        `<div style="font-size:0.78rem; background:#f8fafc; padding:0.45rem 0.6rem; border-radius:4px; margin-bottom:0.6rem; border-left:3px solid #0284c7; color:#334155;">
            <strong style="color:#0369a1;">Suggested Practice:</strong> ${tool.suggested_practice}
        </div>` : "";

    const resources = Array.isArray(tool.learning_resources) ? tool.learning_resources : [];
    const resourceBox = resources.length > 0 ? `
        <div style="margin-bottom:0.65rem; background:#f0fdf4; border:1px solid #bbf7d0; border-radius:6px; padding:0.5rem 0.65rem; font-size:0.8rem;">
            <strong style="color:#166534; text-transform:uppercase; font-size:0.72rem; display:block; margin-bottom:0.25rem;">
                📚 Free Learning Resources:
            </strong>
            <ul style="margin:0; padding-left:1.1rem; font-size:0.78rem; color:#15803d;">
                ${resources.map(r => `
                    <li style="margin-bottom:0.2rem;">
                        <a href="${r.url}" target="_blank" rel="noopener" style="color:#15803d; font-weight:600; text-decoration:none;">${r.title}</a>
                        <span style="color:#64748b; font-size:0.72rem;"> (${r.source})</span>
                    </li>
                `).join("")}
            </ul>
        </div>
    ` : "";

    return `
        <div class="card tool-card"
             data-tool-name="${tool.name.toLowerCase()}"
             data-tool-category="${tool.category.toLowerCase()}"
             data-tool-desc="${tool.description.toLowerCase()}"
             data-tool-subtopic="${(tool.subtopic || '').toLowerCase()}"
             data-tool-co="${(tool.course_outcomes || '').toLowerCase()}">
            <div class="card-meta">
                <span class="badge badge-info">${tool.category}</span>
                <span class="badge badge-success">${tool.access_tier}</span>
            </div>
            <h3 class="card-title" style="margin-bottom:0.35rem; font-size:1.05rem;">${tool.name}</h3>
            <p style="font-size:0.83rem; color:var(--text-muted); margin-bottom:0.55rem; line-height:1.4;">${tool.description}</p>
            
            ${practiceBox}
            ${resourceBox}

            <div style="font-size:0.75rem; color:var(--text-light); margin-bottom:0.25rem;">
                <strong>Licensing:</strong> ${tool.license_status}
            </div>
            <div style="font-size:0.75rem; color:var(--text-light); margin-bottom:0.75rem;">
                <strong>Privacy:</strong> ${tool.privacy_review_status}
            </div>

            <div style="margin-top:auto; display:flex; gap:0.5rem; flex-wrap:wrap;">
                <button class="btn btn-primary btn-sm" onclick="promptToolEvidence('${tool.id}', '${tool.name.replace(/'/g, "\\'")}')">Submit Tool Evidence</button>
                ${docBtn}
            </div>
        </div>
    `;
}

function filterToolsRealtime() {
    const q = document.getElementById("toolSearchInput")?.value.toLowerCase().trim() || "";
    const trackSections = document.querySelectorAll("#toolsGroupedContainer .track-tool-section");
    let totalVisible = 0;

    trackSections.forEach(trackSec => {
        let trackHasVisible = false;
        const subtopicBlocks = trackSec.querySelectorAll(".subtopic-tool-block");

        subtopicBlocks.forEach(subBlock => {
            let subHasVisible = false;
            const cards = subBlock.querySelectorAll(".tool-card");

            cards.forEach(card => {
                const name = card.getAttribute("data-tool-name") || "";
                const cat = card.getAttribute("data-tool-category") || "";
                const desc = card.getAttribute("data-tool-desc") || "";
                const sub = card.getAttribute("data-tool-subtopic") || "";
                const co = card.getAttribute("data-tool-co") || "";

                if (!q || name.includes(q) || cat.includes(q) || desc.includes(q) || sub.includes(q) || co.includes(q)) {
                    card.style.display = "flex";
                    subHasVisible = true;
                    trackHasVisible = true;
                    totalVisible++;
                } else {
                    card.style.display = "none";
                }
            });

            subBlock.style.display = subHasVisible ? "block" : "none";
        });

        trackSec.style.display = trackHasVisible ? "block" : "none";
    });

    const countBadge = document.getElementById("toolCountBadge");
    if (countBadge) {
        countBadge.textContent = q ? `Showing ${totalVisible} Tools Matching Search` : `${totalVisible} Tools in Catalog`;
    }
}

// 3. Project Bank View
function loadProjects() {
    const trackId = document.getElementById("projectTrackFilter")?.value || "";
    const specId = document.getElementById("projectSpecializationFilter")?.value || "";
    const diff = document.getElementById("projectDifficultyFilter")?.value || "";
    const domain = document.getElementById("projectDomainFilter")?.value || "";

    let url = "/api/v1/projects?";
    if (domain) url += `domain=${encodeURIComponent(domain)}&`;
    if (trackId) url += `track_id=${encodeURIComponent(trackId)}&`;
    if (specId) url += `specialization_id=${encodeURIComponent(specId)}&`;
    if (diff) url += `difficulty=${encodeURIComponent(diff)}&`;

    fetch(url)
        .then(r => r.json())
        .then(res => {
            const container = document.getElementById("projectsList");
            const badge = document.getElementById("projectCountBadge");
            if (badge) badge.textContent = `${res.data.length} Projects Available`;

            container.innerHTML = "";
            if (res.data.length === 0) {
                container.innerHTML = `<div style="grid-column:1/-1; text-align:center; padding:2rem; color:var(--text-muted);">No projects match the selected filters.</div>`;
                return;
            }

            res.data.forEach(p => {
                const trackName = p.track_name || "General";
                const modules = p.track_modules || "";
                const trackTools = p.track_tools || p.recommended_tools || "";
                const stars = "★".repeat(p.difficulty_level) + "☆".repeat(4 - Math.min(4, p.difficulty_level));

                // Difficulty labels & colors
                const diffLabels = ["", "Level 1: Beginner", "Level 2: Intermediate", "Level 3: Advanced", "Level 4: Capstone (Job-Ready)"];
                const diffColors = ["", "#16a34a", "#2563eb", "#9333ea", "#d97706"];
                const diffLabel = diffLabels[p.difficulty_level] || `Level ${p.difficulty_level}`;
                const diffColor = diffColors[p.difficulty_level] || "#475569";

                const card = document.createElement("div");
                card.className = "card";
                card.innerHTML = `
                    <div class="card-meta">
                        <span class="badge badge-info">${p.domain}</span>
                        ${p.specialization_name ? `<span class="badge badge-warning" style="background:#eff6ff; color:#1d4ed8;">🧩 ${escHtml(p.specialization_name)}</span>` : ""}
                        <span style="background:${diffColor}; color:white; padding:2px 8px; border-radius:12px; font-size:0.72rem; font-weight:600;">
                            ${diffLabel} ${stars}
                        </span>
                        <span class="badge badge-success">${p.license}</span>
                    </div>
                    <h3 class="card-title">${p.title}</h3>

                    <!-- Track + Module mapping -->
                    <div style="background:#f0f7ff; border:1px solid #c0dbff; border-radius:6px; padding:0.5rem 0.7rem; margin-bottom:0.6rem; font-size:0.82rem;">
                        <div style="margin-bottom:0.2rem;">
                            <span style="color:#1a56a0; font-weight:700;">🎯 Track:</span>
                            <span style="color:#1a56a0;"> ${trackName}</span>
                        </div>
                        ${modules ? `<div style="margin-bottom:0.2rem;">
                            <span style="color:#1a56a0; font-weight:700;">📋 Modules:</span>
                            <span style="color:#555;"> ${modules}</span>
                        </div>` : ''}
                        ${trackTools ? `<div>
                            <span style="color:#1a56a0; font-weight:700;">🔧 Key Tools:</span>
                            <span style="color:#555;"> ${trackTools}</span>
                        </div>` : ''}
                    </div>

                    <p style="font-size:0.85rem; color:var(--text-muted); margin-bottom:0.5rem;"><strong>Beneficiary:</strong> ${p.beneficiary}</p>
                    <p style="font-size:0.85rem; color:var(--text-muted); margin-bottom:0.5rem;"><strong>Problem:</strong> ${p.problem_statement}</p>
                    <p style="font-size:0.85rem; color:var(--text-muted); margin-bottom:0.75rem;"><strong>Success Metric:</strong> ${p.success_metric}</p>
                    <div style="font-size:0.8rem; color:var(--text-light); margin-bottom:1rem;">
                        <strong>Effort:</strong> ~${p.estimated_hours} hrs &middot; <strong>Rubric:</strong> v${p.rubric_version || '2.0.0'}
                    </div>
                    <div style="margin-top:auto; display:flex; gap:0.5rem; flex-wrap:wrap;">
                        <button class="btn btn-primary btn-sm" onclick="selectStudentProject('${p.id}')">Select This Project</button>
                        <button class="btn btn-outline btn-sm" onclick="showScaffoldModal('${p.title.replace(/'/g, "\\'")}', '${p.domain}', '${(trackTools || '').replace(/'/g, "\\'")}', '${p.problem_statement.replace(/'/g, "\\'")}')">🚀 Starter Boilerplate & AI Prompt</button>
                        ${p.source_url ? `<a href="${p.source_url}" target="_blank" rel="noopener" class="btn btn-outline btn-sm">Dataset / Docs</a>` : ''}
                    </div>
                `;
                container.appendChild(card);
            });
        });
}

function selectStudentProject(projectKitId) {
    if (!currentUserProfile) return;
    const cohortId = currentUserProfile.active_cohort?.id || "cohort-sem3-pilot";

    fetch("/api/v1/student-projects", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({
            cohort_id: cohortId,
            project_kit_id: projectKitId,
            mandatory: true
        })
    })
    .then(r => r.json().then(data => ({ status: r.status, body: data })))
    .then(({ status, body }) => {
        if (status === 201) {
            alert("Project selected successfully! Your 4-week learning plan has been initialized.");
            switchView("view-student-workspace");
        } else {
            alert(`Project selection rejected: ${body.detail || body.message || "Unknown error"}`);
        }
    })
    .catch(err => alert("Error selecting project: " + err));
}

// 4. Student Workspace View
function loadStudentWorkspace() {
    loadFoundationStatus();
    loadTrackJourney();
    loadCurrentStudentProject();
    loadSkillPassport();
}

function switchWorkspaceSubtab(tabKey) {
    const panels = {
        "learning-path": { el: "wsPanelLearningPath", btn: "wsTabPathBtn" },
        "capstone-project": { el: "wsPanelCapstoneProject", btn: "wsTabProjectBtn" },
        "skill-passport": { el: "wsPanelSkillPassport", btn: "wsTabPassportBtn" },
    };
    Object.entries(panels).forEach(([key, ids]) => {
        const panel = document.getElementById(ids.el);
        const btn = document.getElementById(ids.btn);
        if (panel) panel.style.display = key === tabKey ? "block" : "none";
        if (btn) btn.classList.toggle("active", key === tabKey);
    });
}

function enrollInTrack(trackId, trackName, specializationId = null) {
    const bodyPayload = { track_id: trackId };
    if (specializationId) bodyPayload.specialization_id = specializationId;

    fetch("/api/v1/tracks/enroll", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify(bodyPayload)
    })
    .then(r => r.json())
    .then(res => {
        loadStudentWorkspace();
        switchView("view-student-workspace");
        switchWorkspaceSubtab("learning-path");
        window.scrollTo({ top: 0, behavior: "smooth" });
    })
    .catch(err => alert("Error enrolling in track: " + err));
}

function selectSpecialization(trackId, specializationId) {
    if (!specializationId) return;
    fetch("/api/v1/tracks/select-specialization", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({ track_id: trackId, specialization_id: specializationId })
    })
    .then(r => r.json())
    .then(res => {
        if (res.message) {
            loadTrackJourney();
        }
    })
    .catch(err => alert("Error updating specialization: " + err));
}

function loadTrackJourney() {
    const container = document.getElementById("trackJourneyContainer");
    if (!container) return;

    fetch("/api/v1/tracks/my-journey", {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        const d = res.data;
        if (!d || !d.has_active_track || !d.track) {
            container.innerHTML = `
                <div class="card" style="border: 2px dashed #38bdf8; background: #f0f9ff; text-align: center; padding: 2rem;">
                    <span style="font-size: 2.2rem;">🚀</span>
                    <h3 style="margin: 0.5rem 0; color: #0369a1;">Select Your Primary Learning Track</h3>
                    <p style="font-size: 0.85rem; color: #64748b; max-width: 580px; margin: 0 auto 1.5rem auto;">
                        Choose 1 of the 6 centrally curated industry tracks to launch your 6 assessment-gated milestones roadmap. Every milestone unlocks upon scoring &ge;80% in its practical competency assessment.
                    </p>
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 0.75rem; text-align: left;">
                        <div class="card" style="margin:0; padding:1rem; cursor:pointer; border:1px solid #bae6fd; background:white;" onclick="enrollInTrack('trk-01', 'AI-assisted Software Development')">
                            <strong style="color:#0284c7; font-size:0.88rem;">💻 Software Development</strong>
                            <p style="font-size:0.75rem; color:#64748b; margin:4px 0 8px 0;">Copilot, Cursor IDE, TDD &amp; REST APIs</p>
                            <button class="btn btn-primary btn-sm" style="width:100%;">Select Track 1</button>
                        </div>
                        <div class="card" style="margin:0; padding:1rem; cursor:pointer; border:1px solid #bae6fd; background:white;" onclick="enrollInTrack('trk-02', 'Data Analytics & Machine Learning')">
                            <strong style="color:#0284c7; font-size:0.88rem;">📊 Data Analytics &amp; ML</strong>
                            <p style="font-size:0.75rem; color:#64748b; margin:4px 0 8px 0;">AutoML, RAG, XAI &amp; Fine-tuning</p>
                            <button class="btn btn-primary btn-sm" style="width:100%;">Select Track 2</button>
                        </div>
                        <div class="card" style="margin:0; padding:1rem; cursor:pointer; border:1px solid #bae6fd; background:white;" onclick="enrollInTrack('trk-03', 'Automation & AI Agents')">
                            <strong style="color:#0284c7; font-size:0.88rem;">🤖 Automation &amp; AI Agents</strong>
                            <p style="font-size:0.75rem; color:#64748b; margin:4px 0 8px 0;">LangChain, Tool Calling &amp; Swarms</p>
                            <button class="btn btn-primary btn-sm" style="width:100%;">Select Track 3</button>
                        </div>
                        <div class="card" style="margin:0; padding:1rem; cursor:pointer; border:1px solid #bae6fd; background:white;" onclick="enrollInTrack('trk-04', 'Engineering & Applied Innovation')">
                            <strong style="color:#0284c7; font-size:0.88rem;">⚙️ Applied Innovation</strong>
                            <p style="font-size:0.75rem; color:#64748b; margin:4px 0 8px 0;">TinyML, Edge AI, Generative CAD</p>
                            <button class="btn btn-primary btn-sm" style="width:100%;">Select Track 4</button>
                        </div>
                        <div class="card" style="margin:0; padding:1rem; cursor:pointer; border:1px solid #bae6fd; background:white;" onclick="enrollInTrack('trk-05', 'AI for Entrepreneurship & Business')">
                            <strong style="color:#0284c7; font-size:0.88rem;">💼 AI for Business</strong>
                            <p style="font-size:0.75rem; color:#64748b; margin:4px 0 8px 0;">Market Sizing &amp; Venture Pitching</p>
                            <button class="btn btn-primary btn-sm" style="width:100%;">Select Track 5</button>
                        </div>
                        <div class="card" style="margin:0; padding:1rem; cursor:pointer; border:1px solid #bae6fd; background:white;" onclick="enrollInTrack('trk-06', 'AI for Creative Design & Digital Media')">
                            <strong style="color:#0284c7; font-size:0.88rem;">🎨 Creative Design &amp; Media</strong>
                            <p style="font-size:0.75rem; color:#64748b; margin:4px 0 8px 0;">Design Systems &amp; AI Video</p>
                            <button class="btn btn-primary btn-sm" style="width:100%;">Select Track 6</button>
                        </div>
                    </div>
                </div>
            `;
            return;
        }

        const t = d.track;
        const p = d.progress_summary;
        const milestones = d.milestones || [];
        const activeSpec = d.active_specialization || t.active_specialization || null;
        const availableSpecs = Array.isArray(d.available_specializations) ? d.available_specializations : [];
        // Cache milestones in global catalog map & studentModulesProgressMap for direct modal launches
        milestones.forEach(m => {
            window._moduleCatalogMap[m.module_id] = {
                id: m.module_id,
                code: m.code,
                title: m.title,
                description: m.description,
                ai_tools: m.ai_tools || [],
                roadmap: m.roadmap || {},
                curated_courses: m.curated_courses || []
            };
        });
        const activeM = milestones.find(m => m.status === "active") || milestones[milestones.length - 1];

        // Render tools cleanly (fixes [object Object] bug on structured tool arrays)
        const renderToolChips = (toolsArr) => {
            if (!Array.isArray(toolsArr) || !toolsArr.length) return "";
    return `
                <div style="margin-bottom:0.75rem;">
                    <div style="font-size:0.75rem; font-weight:700; color:#4c1d95; margin-bottom:0.35rem;">🤖 Recommended AI Tools Stack for This Milestone:</div>
                    <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(210px, 1fr)); gap:0.4rem;">
                        ${toolsArr.map(tool => {
                            const tName = typeof tool === "string" ? tool : (tool.name || "AI Tool");
                            const tTier = typeof tool === "object" ? (tool.tier || "Tool") : "AI Tool";
                            const tPurpose = typeof tool === "object" ? (tool.purpose || "") : "";
                            const tUrl = typeof tool === "object" && tool.url ? tool.url : "#";
    return `
                                <div style="background:white; border:1px solid #c4b5fd; border-radius:6px; padding:0.4rem 0.55rem; font-size:0.75rem;">
                                    <div style="display:flex; justify-content:space-between; align-items:center; gap:0.3rem;">
                                        <a href="${escHtml(tUrl)}" target="_blank" rel="noopener" style="font-weight:700; color:#5b21b6; text-decoration:none;">🔗 ${escHtml(tName)}</a>
                                        <span style="font-size:0.64rem; background:#ede9fe; color:#6d28d9; padding:1px 5px; border-radius:4px;">${escHtml(tTier)}</span>
                                    </div>
                                    ${tPurpose ? `<div style="font-size:0.7rem; color:#64748b; margin-top:2px; line-height:1.25;">${escHtml(tPurpose)}</div>` : ""}
                                </div>
                            `;
                        }).join("")}
                    </div>
                </div>
            `;
        };

        // Active milestone gating helpers
        const amEvStatus = activeM?.evidence_status || "pending";
        const amQuizOpen = Boolean(activeM?.quiz_unlocked);
        const amCooldown = activeM?.cooldown_remaining_seconds || 0;
        const amChecklistDone = ["phase_1", "phase_2", "phase_3", "phase_4"].filter(k => activeM?.checklist_state?.[k]).length;

        // Milestone Stepper HTML
        const stepperHtml = milestones.map(m => {
            const isComp = m.status === "completed";
            const isAct = m.status === "active";
            const bg = isComp ? "#16a34a" : (isAct ? "#0284c7" : "#cbd5e1");
            const color = (isComp || isAct) ? "#ffffff" : "#475569";
            const icon = isComp ? "✓" : (isAct ? `M${m.milestone_number}` : "🔒");
            const shadow = isAct ? "box-shadow: 0 0 0 4px rgba(2, 132, 199, 0.25);" : "";

    return `
                <div style="display:flex; flex-direction:column; align-items:center; text-align:center; min-width:92px; position:relative;">
                    <div style="width:36px; height:36px; border-radius:50%; background:${bg}; color:${color}; font-weight:700; font-size:0.8rem; display:flex; align-items:center; justify-content:center; margin-bottom:4px; ${shadow} transition:all 0.3s ease;">
                        ${icon}
                    </div>
                    <div style="font-size:0.75rem; font-weight:700; color:#0f172a;">${escHtml(m.code)}</div>
                    <div style="font-size:0.62rem; font-weight:700; color:${m.is_common_core ? '#0369a1' : '#6d28d9'};">
                        Sem ${m.target_semester || (m.milestone_number + 1)} &middot; ${m.is_common_core ? 'Common Core' : 'Spec'}
                    </div>
                    <div style="font-size:0.68rem; color:${isComp ? '#16a34a' : (isAct ? '#0284c7' : '#64748b')}; font-weight:600;">
                        ${isComp ? `Passed (${m.score_percent || 100}%)` : (isAct ? (m.evidence_status === 'submitted' ? 'Exam Unlocked' : 'Doing Lab') : 'Locked')}
                    </div>
                </div>
            `;
        }).join(`
            <div style="flex:1; height:3px; background:#e2e8f0; margin-top:18px; min-width:20px;"></div>
        `);

        // Target roles string
        const rolesSource = (activeSpec && Array.isArray(activeSpec.target_roles) && activeSpec.target_roles.length) ? activeSpec.target_roles : t.target_roles;
        const rolesList = Array.isArray(rolesSource) ? rolesSource.map(r => r.title || r).slice(0, 3) : [];

        const specSelectorBar = availableSpecs.length > 1 ? `
            <div style="background:#eff6ff; border:1px solid #bfdbfe; border-radius:8px; padding:0.65rem 0.85rem; margin-bottom:1rem; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                <div>
                    <div style="font-size:0.74rem; font-weight:800; color:#1e3a8a; text-transform:uppercase;">
                        🧩 Sem 5–7 Specialization (${d.student_branch ? `Branch: ${escHtml(d.student_branch)} · ` : ''}100% Sem 2–4 Core Preserved)
                    </div>
                    <div style="font-size:0.76rem; color:#334155;">Choose or preview your Sem 5–7 specialization below (no branch restriction):</div>
                </div>
                <select class="form-control" style="max-width:340px; font-weight:700; font-size:0.8rem;" onchange="selectSpecialization('${t.id}', this.value)" aria-label="Select Sem 5-7 Specialization">
                    ${availableSpecs.map(sp => `
                        <option value="${sp.id}" ${activeSpec && sp.id === activeSpec.id ? 'selected' : ''}>
                            ${sp.recommended_for_branch ? '⭐ ' : ''}${escHtml(sp.name)}${sp.recommended_for_branch ? ' (Recommended)' : ''}
                        </option>
                    `).join("")}
                </select>
            </div>
        ` : (activeSpec ? `
            <div style="background:#f0fdf4; border:1px solid #bbf7d0; border-radius:8px; padding:0.5rem 0.75rem; margin-bottom:1rem; font-size:0.78rem; color:#166534;">
                <strong>🎯 Sem 5–7 Continuing Specialization:</strong> ${escHtml(activeSpec.name)}
            </div>
        ` : "");

        container.innerHTML = `
            <div class="card" style="background:#ffffff; border:1px solid #cbd5e1; border-radius:12px; padding:1.25rem; margin-bottom:1.5rem; box-shadow:0 4px 6px -1px rgba(0,0,0,0.05);">
                <!-- Top Track Roadmap Header -->
                <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:0.75rem; margin-bottom:1rem;">
                    <div>
                        <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                            <span class="badge badge-success" style="font-size:0.72rem; padding:3px 8px;">Active Learning Roadmap</span>
                            <span class="badge badge-info" style="font-size:0.72rem; padding:3px 8px;">Track ${escHtml(t.code)}</span>
                            ${activeSpec ? `<span class="badge" style="background:#ede9fe; color:#6d28d9; font-size:0.72rem; padding:3px 8px;">🧩 ${escHtml(activeSpec.name)}</span>` : ""}
                        </div>
                        <h3 style="margin:0.35rem 0 0.2rem 0; font-size:1.25rem; color:#0f172a;">${escHtml(t.name)}</h3>
                        <p style="font-size:0.82rem; color:#64748b; margin:0;">
                            ${rolesList.length ? `Target Roles: <strong>${escHtml(rolesList.join(", "))}</strong> &middot; ` : ""}
                            Sem 2–4 Common Core &rarr; Sem 5–7 Specialization
                        </p>
                    </div>
                    <div style="text-align:right;">
                        <button class="btn btn-outline btn-sm" onclick="switchView('view-tracks')" style="font-size:0.75rem; padding:4px 10px;">
                            🔄 Change Track
                        </button>
                        <div style="font-size:0.75rem; color:#64748b; margin-top:4px;">
                            ${p.completed_milestones} of ${p.total_milestones} Cleared (${p.progress_percent}%)
                        </div>
                    </div>
                </div>

                ${specSelectorBar}

                <!-- Animated Track Progress Bar -->
                <div style="background:#e2e8f0; border-radius:999px; height:8px; overflow:hidden; margin-bottom:1.5rem;">
                    <div style="background:linear-gradient(90deg, #0284c7 0%, #16a34a 100%); height:100%; width:${p.progress_percent}%; transition:width 0.5s ease;"></div>
                </div>

                <!-- Milestone Stepper -->
                <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:1rem 0.5rem; margin-bottom:1.25rem; overflow-x:auto;">
                    <div style="display:flex; align-items:flex-start; justify-content:space-between; min-width:540px; padding:0 0.5rem;">
                        ${stepperHtml}
                    </div>
                </div>

                <!-- Clean Active Module Summary (Single Header, Zero Duplicate Checklists) -->
                ${activeM ? (() => {
                    const toolProg = activeM.tool_evidence_progress || {};
                    const subTools = toolProg.submitted_tools_count || 0;
                    const reqTools = toolProg.required_tools_count || 0;
                    const assessProf = activeM.roadmap?.assessment_profile || {};
                    const passReq = assessProf.passing_score_percent || 70;
                    return `
                        <div class="next-step-hero" style="margin-bottom:0.85rem;">
                            <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:0.65rem;">
                                <div style="flex:1; min-width:250px;">
                                    <div style="display:flex; align-items:center; gap:0.45rem; flex-wrap:wrap; margin-bottom:0.2rem;">
                                        <span class="badge" style="background:var(--primary-light); color:var(--primary-color);">Current Module · ${escHtml(activeM.code)}</span>
                                        <span class="badge ${subTools >= reqTools && reqTools > 0 ? 'badge-success' : 'badge-warning'}">${subTools}/${reqTools} Tool Links Submitted</span>
                                    </div>
                                    <h4 style="margin:0.15rem 0 0.25rem 0; font-size:1.06rem; color:var(--text-main);">
                                        ${escHtml(activeM.code)}: ${escHtml(activeM.title)}
                                    </h4>
                                    <p style="font-size:0.84rem; color:var(--text-main); margin:0; line-height:1.45;">
                                        ${escHtml(activeM.roadmap?.plain_english_hook || activeM.description || '')}
                                    </p>
                                    ${activeM.roadmap?.track_bridge_note ? `
                                        <div style="margin-top:0.55rem; background:#eff6ff; border:1px solid rgba(37,99,235,0.22); border-radius:7px; padding:0.45rem 0.65rem; font-size:0.76rem; color:#1e3a8a;">
                                            <strong>Why this matters for ${escHtml(t.name)}:</strong> ${escHtml(activeM.roadmap.track_bridge_note)}
                                        </div>
                                    ` : ''}
                                </div>
                                <div style="display:flex; gap:0.45rem; flex-wrap:wrap; align-items:center;">
                                    ${amQuizOpen ? (amCooldown > 0 ? `
                                        <button type="button" class="btn btn-outline btn-sm" onclick="openCompetencyQuiz('${activeM.module_id}', '${escHtml(activeM.code)}', '${escHtml(activeM.title)}')">
                                            Test Cooldown (${formatCooldownDuration(amCooldown)})
                                        </button>
                                    ` : `
                                        <button type="button" class="btn btn-primary btn-sm" onclick="openCompetencyQuiz('${activeM.module_id}', '${escHtml(activeM.code)}', '${escHtml(activeM.title)}')">
                                            Take Final Module Test (&ge;${passReq}%)
                                        </button>
                                    `) : ''}
                                    ${activeM.status === 'completed' && (activeM.target_semester || 2) >= 5 ? `
                                        <button type="button" class="btn btn-outline btn-sm" onclick="openGoldWalkthroughModal('${activeM.module_id}', '${escHtml(activeM.code)}')">Go for Gold ⭐</button>
                                    ` : ''}
                                </div>
                            </div>
                        </div>
                    `;
                })() : ''}

                <!-- 2-Column Guided Course Player -->
                ${activeM && activeM.status !== "completed" ? `
                    <div style="margin-bottom:0.5rem;">
                        ${activeM.faculty_feedback ? `
                            <div class="clean-subcard" style="margin-bottom:0.75rem; border-left:3px solid ${amEvStatus === 'needs_revision' ? 'var(--danger-color)' : 'var(--success-color)'}; font-size:0.81rem;">
                                <strong>Faculty Feedback:</strong> ${escHtml(activeM.faculty_feedback)}
                            </div>
                        ` : ""}
                        ${renderComprehensiveModuleRoadmap({ id: activeM.module_id, code: activeM.code, title: activeM.title, roadmap: activeM.roadmap }, activeM)}
                    </div>
                ` : `
                    <div style="background:#f0fdf4; border:1px solid #86efac; border-radius:10px; padding:1.25rem; text-align:center; margin-bottom:1rem;">
                        <span style="font-size:2rem;">🏆</span>
                        <h4 style="margin:0.25rem 0; font-size:1.15rem; color:#15803d;">Track Mastery Achieved!</h4>
                        <p style="font-size:0.85rem; color:#166534; margin:0 0 1rem 0;">
                            You have completed all Proof-of-Work &amp; Exam-gated milestones in <strong>${escHtml(t.name)}</strong>.
                        </p>
                        <div style="display:flex; justify-content:center; gap:0.5rem;">
                            <button class="btn btn-primary btn-sm" onclick="openPublicPortfolio(currentUserId)">🎓 View in Public Portfolio</button>
                            <button class="btn btn-outline btn-sm" onclick="openResumeBuilder(currentUserId)">📄 View ATS Resume</button>
                        </div>
                    </div>
                `}
            </div>
        `;
    })
    .catch(err => {
        container.innerHTML = `<div style="color:#dc2626; padding:1rem;">Error loading track milestone roadmap: ${err}</div>`;
    });
}

function loadFoundationStatus() {
    const banner = document.getElementById("foundationStatusCard");
    if (!banner) return;
    Promise.all([
        fetch("/api/v1/foundation/status", { headers: { "X-User-Id": currentUserId } }).then(r => r.json()).catch(() => ({})),
        fetch("/api/v1/tracks/onboarding/ai-000", { headers: { "X-User-Id": currentUserId } }).then(r => r.json()).catch(() => ({}))
    ]).then(([fRes, aiRes]) => {
        const d = fRes.data || {};
        const ai000 = aiRes.data || {};
        banner.style.display = "block";
        if (ai000.completed) {
            banner.innerHTML = `
                <div class="clean-subcard" style="background:#f0fdf4; border-color:#86efac; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem; padding:0.55rem 0.85rem;">
                    <div style="font-size:0.8rem; color:#166534;">
                        <span class="badge badge-success">AI-000 Verified ✓</span>
                        <strong style="margin-left:0.4rem;">AI Literacy &amp; Data Privacy Onboarding Passed (${ai000.quiz_score_last || 100}%)</strong>
                    </div>
                    <button type="button" class="btn btn-outline btn-sm" onclick="openAi000OnboardingModal()">Review AI-000</button>
                </div>
            `;
        } else {
            banner.innerHTML = `
                <div class="clean-subcard" style="background:#fffbeb; border-color:#fcd34d; border-left:4px solid #d97706; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.6rem; padding:0.75rem 1rem;">
                    <div>
                        <span class="badge badge-warning">Step 0 · Mandatory 20-Min Start</span>
                        <strong style="margin-left:0.4rem; color:#0f172a;">Complete AI-000: Prompting, Verification &amp; Data Privacy Hygiene</strong>
                        <div style="font-size:0.78rem; color:#475569; margin-top:2px;">
                            Learn how to verify AI mistakes and protect personal data before starting your track modules${d.primary_track ? ` in <strong>${escHtml(d.primary_track.name)}</strong>` : ""}.
                        </div>
                    </div>
                    <button type="button" class="btn btn-primary btn-sm" onclick="openAi000OnboardingModal()">Start AI-000 Onboarding &rarr;</button>
                </div>
            `;
        }
    });
}

function submitSampleFoundation() {
    fetch("/api/v1/foundation/submit", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({
            cohort_id: currentUserProfile?.active_cohort?.id || "cohort-sem3-pilot",
            evidence_summary: "Completed responsible AI prompting tutorial, data privacy check on campus repo, and generated test synthesis output.",
            evidence_url: "https://github.com/institution/ai-foundation-evidence"
        })
    })
    .then(r => r.json())
    .then(res => {
        alert("Foundation evidence submitted and verified!");
        loadFoundationStatus();
    });
}

function loadCurrentStudentProject() {
    fetch("/api/v1/student-projects/current", {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        const p = res.data;
        const container = document.getElementById("myProjectContainer");
        if (!p) {
            container.innerHTML = `
                <div style="text-align:center; padding:2rem; background:white; border-radius:var(--radius-md); border:1px solid var(--border-color);">
                    <h3 style="margin-bottom:0.5rem;">No Active Project Selected</h3>
                    <p style="color:var(--text-muted); margin-bottom:1rem;">You have not selected your mandatory project for this semester.</p>
                    <button class="btn btn-primary" onclick="switchView('view-projects')">Explore Project Bank</button>
                </div>
            `;
            return;
        }

        container.innerHTML = `
            <div class="card" style="margin-bottom:1.5rem;">
                <div class="card-meta">
                    <span class="badge badge-info">${p.project_kit ? p.project_kit.domain : "General"}</span>
                    <span class="badge badge-success">Status: ${p.status.toUpperCase()}</span>
                    <span class="badge badge-warning">Difficulty: Level ${p.difficulty_level}/5</span>
                </div>
                <h3 class="card-title">${p.title}</h3>
                <p style="font-size:0.9rem; color:var(--text-muted); margin-bottom:0.5rem;"><strong>Beneficiary:</strong> ${p.project_kit?.beneficiary || "Campus Community"}</p>
                <p style="font-size:0.9rem; color:var(--text-muted); margin-bottom:0.5rem;"><strong>Success Metric:</strong> ${p.project_kit?.success_metric || "Functional verification"}</p>
            </div>
            
            <div class="card" style="margin-bottom:1.5rem;">
                <h4 style="margin-bottom:1rem;">Milestone Progress (Semesters 3–7 Cycle)</h4>
                <div id="milestonesProgressList">Loading milestones...</div>
            </div>

            <div class="card">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1rem;">
                    <h4>Rolling 4-Week Learning Plan (Customizable Tasks)</h4>
                    <button class="btn btn-outline btn-sm" onclick="regeneratePlan()">Refresh Suggestions</button>
                </div>
                <p style="font-size:0.85rem; color:var(--text-muted); margin-bottom:1rem;">
                    <em>Note: You can edit or add learning activities. Milestone deadlines and required competency standards remain strictly locked.</em>
                </p>
                <div id="learningPlanTasksList">Loading tasks...</div>
            </div>
        `;

        loadProjectMilestones(p.id);
        loadLearningPlan();
    });
}

function loadProjectMilestones(projectId) {
    fetch(`/api/v1/milestones/project/${projectId}`, {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        const d = res.data;
        const container = document.getElementById("milestonesProgressList");
        if (!container) return;
        container.innerHTML = "";

        const total = d.milestones.length;
        const completed = d.milestones.filter(m => m.is_submitted).length;
        const pct = total > 0 ? Math.round((completed / total) * 100) : 0;
        
        const progHeader = document.createElement("div");
        progHeader.style.marginBottom = "1.25rem";
        progHeader.style.background = "#f8fafc";
        progHeader.style.border = "1px solid #e2e8f0";
        progHeader.style.borderRadius = "8px";
        progHeader.style.padding = "0.75rem 1rem";
        progHeader.innerHTML = `
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.4rem; flex-wrap:wrap; gap:0.4rem;">
                <span style="font-size:0.85rem; font-weight:700; color:#0f172a;">
                    🚀 Project Progress: ${completed} of ${total} Milestones Verified (${pct}%)
                </span>
                <span class="badge ${pct === 100 ? "badge-success" : pct > 0 ? "badge-info" : "badge-warning"}">
                    ${pct === 100 ? "Ready for Department Defense" : pct > 0 ? "Milestones in Progress" : "Initiation Stage"}
                </span>
            </div>
            <div style="height:10px; background:#e2e8f0; border-radius:5px; overflow:hidden;">
                <div style="width:${pct}%; height:100%; background:linear-gradient(90deg, #2563eb, #10b981); transition:width 0.4s ease;"></div>
            </div>
        `;
        container.appendChild(progHeader);

        d.milestones.forEach(m => {
            const step = document.createElement("div");
            step.className = "milestone-step";
            step.innerHTML = `
                <div class="step-number ${m.is_submitted ? "completed" : ""}">
                    ${m.is_submitted ? "✓" : m.number}
                </div>
                <div class="step-content">
                    <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                        <strong>Milestone ${m.number}: ${m.title}</strong>
                        <span class="badge ${m.is_submitted ? "badge-success" : "badge-warning"}">
                            ${m.is_submitted ? "Submitted" : "Pending"}
                        </span>
                    </div>
                    <p style="font-size:0.85rem; color:var(--text-muted); margin:0.35rem 0;">${m.requirements_summary}</p>
                    <div style="font-size:0.8rem; color:var(--text-light); margin-bottom:0.5rem;">
                        <strong>Due Date:</strong> ${new Date(m.due_at).toLocaleDateString()}
                    </div>
                    ${!m.is_submitted ? `
                        <button class="btn btn-primary btn-sm" onclick="showMilestoneSubmissionModal('${m.milestone_id}', '${m.title}')">
                            Submit Evidence Artifacts
                        </button>
                    ` : `
                        <div style="font-size:0.8rem; color:var(--success-color);">
                            Attempt #${m.latest_submission.attempt_number} evaluated.
                        </div>
                    `}
                </div>
            `;
            container.appendChild(step);
        });
    });
}

function showMilestoneSubmissionModal(milestoneId, milestoneTitle) {
    showPreflightModal(milestoneId, milestoneTitle);
}

function loadLearningPlan() {
    fetch("/api/v1/learning-plans/current", {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        const d = res.data;
        const container = document.getElementById("learningPlanTasksList");
        if (!container || !d) return;
        container.innerHTML = "";

        d.tasks.forEach(t => {
            const row = document.createElement("div");
            row.style.cssText = "display:flex; justify-content:space-between; align-items:center; padding:0.5rem 0; border-bottom:1px solid var(--border-color); font-size:0.85rem;";
            row.innerHTML = `
                <div>
                    <strong>Week ${t.week_number}:</strong> ${t.title}
                    <div style="font-size:0.8rem; color:var(--text-muted);">${t.description || ""}</div>
                </div>
                <div style="display:flex; align-items:center; gap:0.5rem;">
                    <span class="badge ${t.status === "completed" ? "badge-success" : "badge-info"}">${t.status}</span>
                    ${t.status !== "completed" ? `
                        <button class="btn btn-outline btn-sm" onclick="markTaskComplete('${t.id}')">Done</button>
                    ` : ""}
                </div>
            `;
            container.appendChild(row);
        });
    });
}

function markTaskComplete(taskId) {
    fetch(`/api/v1/learning-plans/tasks/${taskId}`, {
        method: "PATCH",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({ status: "completed" })
    })
    .then(() => loadLearningPlan());
}

function regeneratePlan() {
    fetch("/api/v1/learning-plans/regenerate", {
        method: "POST",
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        alert(res.data.message);
        loadLearningPlan();
    });
}

// 5. Skill & Tool Passport View
function loadSkillPassport() {
    fetch("/api/v1/me/skill-passport", {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        const d = res.data;
        const container = document.getElementById("skillPassportContainer");
        if (!container) return;

        container.innerHTML = `
            <div class="card" style="margin-bottom:1.5rem;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1rem;">
                    <h3>AI Skill Passport & AI Tool Passport</h3>
                    <div>
                        <button class="btn btn-outline btn-sm" onclick="showPassportModal()" style="margin-right:0.5rem;">🎓 Export Official Certificate</button>
                        ${d.share_status.share_enabled ? `
                            <button class="btn btn-outline btn-sm" onclick="revokeShareLink()">Revoke Share Link</button>
                            <span class="badge badge-success" style="margin-left:0.5rem;">Publicly Shared</span>
                        ` : `
                            <button class="btn btn-primary btn-sm" onclick="enableShareLink()">Enable Public Share Link</button>
                            <span class="badge badge-warning" style="margin-left:0.5rem;">Private by Default</span>
                        `}
                    </div>
                </div>
                
                ${d.share_status.share_enabled ? `
                    <div style="background:var(--primary-light); padding:0.5rem 0.75rem; border-radius:var(--radius-sm); font-size:0.8rem; margin-bottom:1rem;">
                        <strong>Public Link:</strong> <a href="${d.share_status.public_url}" target="_blank">${window.location.origin}${d.share_status.public_url}</a>
                    </div>
                ` : ""}

                <div class="grid-2" style="margin-bottom:1rem;">
                    <div>
                        <h4 style="font-size:0.85rem; text-transform:uppercase; color:var(--text-light); margin-bottom:0.25rem;">Skill Baseline</h4>
                        <p style="font-size:0.85rem; color:var(--text-main);">${d.baseline_assessment}</p>
                    </div>
                    <div>
                        <h4 style="font-size:0.85rem; text-transform:uppercase; color:var(--text-light); margin-bottom:0.25rem;">Demonstrated Growth</h4>
                        <p style="font-size:0.85rem; color:var(--text-main);">${d.growth_notes}</p>
                    </div>
                </div>

                <h4 style="font-size:0.95rem; margin-top:1rem; margin-bottom:0.5rem;">Faculty-Verified Competencies</h4>
                ${d.verified_competencies.length === 0 ? `<p style="font-size:0.85rem; color:var(--text-muted);">No verified competencies recorded yet. Submissions pending faculty review.</p>` : `
                    <ul style="font-size:0.85rem; padding-left:1.2rem;">
                        ${d.verified_competencies.map(vc => `<li><strong>${vc.statement}</strong> (Verified: ${new Date(vc.decided_at).toLocaleDateString()})</li>`).join("")}
                    </ul>
                `}

                <h4 style="font-size:0.95rem; margin-top:1.5rem; margin-bottom:0.5rem;">AI Tool Passport (Claimed vs Demonstrated vs Verified)</h4>
                ${d.ai_tool_passport.length === 0 ? `<p style="font-size:0.85rem; color:var(--text-muted);">No AI tool usage evidence submitted yet.</p>` : `
                    <div class="table-responsive">
                        <table>
                            <thead>
                                <tr><th>Tool Name</th><th>Category</th><th>Activity Description</th><th>Proficiency Level</th><th>Verification</th></tr>
                            </thead>
                            <tbody>
                                ${d.ai_tool_passport.map(t => `
                                    <tr>
                                        <td><strong>${escHtml(t.tool_name)}</strong></td>
                                        <td>${escHtml(t.category)}</td>
                                        <td>
                                            ${escHtml(t.activity_description)}
                                            ${t.artifact_ref ? `<div><a href="${escHtml(t.artifact_ref)}" target="_blank" rel="noopener" style="font-size:0.74rem; color:#0369a1;">🔗 Artifact Link</a></div>` : ""}
                                        </td>
                                        <td><span class="badge ${t.proficiency_level === 'faculty_verified' ? 'badge-success' : (t.proficiency_level === 'demonstrated' ? 'badge-info' : 'badge-warning')}">${escHtml(t.proficiency_level)}</span></td>
                                        <td>${t.verified_by ? `✅ Verified by ${escHtml(t.verified_by)}` : '⏳ Pending Faculty Audit'}</td>
                                    </tr>
                                `).join("")}
                            </tbody>
                        </table>
                    </div>
                `}
            </div>
        `;
    });
}

function enableShareLink() {
    fetch("/api/v1/me/skill-passport/share", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({ share_enabled: true, expires_in_days: 30 })
    })
    .then(r => r.json())
    .then(res => {
        alert("Public share link created! It is time-limited and can be revoked at any time.");
        loadSkillPassport();
    });
}

function revokeShareLink() {
    fetch("/api/v1/me/skill-passport/share", {
        method: "DELETE",
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        alert("Public share link revoked immediately.");
        loadSkillPassport();
    });
}

function promptToolEvidence(toolId, toolName) {
    const activity = prompt(`Log Claimed Practice with ${toolName}:\nDescribe the real engineering task, prompt workflow, and what you verified manually (min 20 chars):`);
    if (!activity || activity.trim().length < 20) {
        if (activity) alert("Please describe your real hands-on task cleanly (>= 20 characters).");
        return;
    }
    const artifactUrl = prompt(`Enter your real deliverable URL for ${toolName} (GitHub repo/PR, Colab notebook, Figma link, etc.):`);
    if (!artifactUrl || !artifactUrl.trim().startsWith("http") || artifactUrl.includes("example.com") || artifactUrl.includes("student/tool-evidence")) {
        alert("Please provide a valid non-placeholder https:// URL to verify your tool usage.");
        return;
    }

    fetch("/api/v1/tools/evidence", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({
            tool_id: toolId,
            activity_description: activity.trim(),
            artifact_ref: artifactUrl.trim()
        })
    })
    .then(async r => {
        const res = await r.json();
        if (!r.ok) throw new Error(res.detail || "Unable to save tool evidence");
        alert("Tool evidence recorded as 'Claimed' in your AI Tool Passport pending Faculty audit!");
        loadSkillPassport();
    })
    .catch(err => alert(err.message || err));
}

// 6. Faculty Review Queue, AI Tool Proof Audit & Question Bank Editor
function switchFacultyTab(tab) {
    const revDiv = document.getElementById("facultyQueueContainer");
    const toolsDiv = document.getElementById("facultyToolEvidenceContainer");
    const qbDiv = document.getElementById("facultyQuestionBankContainer");
    const govDiv = document.getElementById("facultyGovernanceContainer");
    const revBtn = document.getElementById("facTabReviewsBtn");
    const toolsBtn = document.getElementById("facTabToolsBtn");
    const qbBtn = document.getElementById("facTabQuestionsBtn");
    const govBtn = document.getElementById("facTabGovernanceBtn");
    if (!revDiv || !toolsDiv) return;

    revDiv.style.display = "none";
    toolsDiv.style.display = "none";
    if (qbDiv) qbDiv.style.display = "none";
    if (govDiv) govDiv.style.display = "none";
    if (revBtn) revBtn.className = "btn btn-outline btn-sm";
    if (toolsBtn) toolsBtn.className = "btn btn-outline btn-sm";
    if (qbBtn) qbBtn.className = "btn btn-outline btn-sm";
    if (govBtn) govBtn.className = "btn btn-outline btn-sm";

    if (tab === "tool-evidence") {
        toolsDiv.style.display = "block";
        if (toolsBtn) toolsBtn.className = "btn btn-primary btn-sm";
        loadFacultyToolEvidenceQueue();
    } else if (tab === "question-bank" && qbDiv) {
        qbDiv.style.display = "block";
        if (qbBtn) qbBtn.className = "btn btn-primary btn-sm";
        loadFacultyQuestionAuditStudio();
    } else if (tab === "governance" && govDiv) {
        govDiv.style.display = "block";
        if (govBtn) govBtn.className = "btn btn-primary btn-sm";
        loadFacultyGovernancePanel();
    } else {
        revDiv.style.display = "block";
        if (revBtn) revBtn.className = "btn btn-primary btn-sm";
    }
}

function loadFacultyGovernancePanel() {
    const el = document.getElementById("facultyGovernanceContainer");
    if (!el) return;
    el.innerHTML = "Loading ToolRegistry, Blackout Windows & Pilot Outcomes...";
    Promise.all([
        fetch("/api/v1/assessments/faculty/tool-registry", { headers: { "X-User-Id": currentUserId } }).then(r => r.json()),
        fetch("/api/v1/assessments/faculty/blackout-windows", { headers: { "X-User-Id": currentUserId } }).then(r => r.json()),
        fetch("/api/v1/assessments/faculty/pilot-outcomes", { headers: { "X-User-Id": currentUserId } }).then(r => r.json()),
    ]).then(([regRes, bwRes, poRes]) => {
        const reg = regRes.data || [];
        const bws = bwRes.data || [];
        const po = poRes.data || {};
        el.innerHTML = `
            <div class="grid-3" style="margin-bottom:1rem;">
                <div class="card"><div class="card-title">Completion Rate</div><div style="font-size:1.5rem; font-weight:700;">${po.progress_and_experience?.completion_rate_percent || 0}%</div><div style="font-size:0.78rem; color:var(--text-muted);">${po.progress_and_experience?.completed_modules || 0} completed modules</div></div>
                <div class="card"><div class="card-title">EvidenceVault SHA-256</div><div style="font-size:1.5rem; font-weight:700;">${po.integrity_and_faculty_load?.evidence_vault_sha256_bundles || 0}</div><div style="font-size:0.78rem; color:var(--text-muted);">Flagged similarity: ${po.integrity_and_faculty_load?.flagged_similarity_submissions || 0} · Cap: 12 vivas/day</div></div>
                <div class="card"><div class="card-title">Gold &amp; Warm-Ups</div><div style="font-size:1.5rem; font-weight:700;">${po.distinction_and_readiness?.gold_walkthroughs_submitted || 0} Gold</div><div style="font-size:0.78rem; color:var(--text-muted);">Warm-ups: ${po.distinction_and_readiness?.warm_ups_completed || 0}</div></div>
            </div>
            <div class="card" style="margin-bottom:1rem;">
                <div class="card-title">Academic Calendar Blackout Windows</div>
                ${bws.map(b => `<div style="font-size:0.82rem; padding:4px 0;"><strong>${escHtml(b.title)}</strong> (${escHtml(b.window_type)}) · ${escHtml(b.start_date)} to ${escHtml(b.end_date)}</div>`).join("")}
            </div>
            <div class="card">
                <div class="card-title">Central ToolRegistry &amp; Free-Tier Parity (${reg.length} Capability Slots)</div>
                <div class="table-responsive">
                    <table>
                        <thead><tr><th>Slot</th><th>Primary Tool</th><th>Free Parity Alternative</th><th>Status</th><th>Verified</th></tr></thead>
                        <tbody>
                            ${reg.map(r => `<tr><td><strong>${escHtml(r.capability_slot)}</strong></td><td>${escHtml(r.primary_tool?.name || '')}</td><td>${escHtml(r.free_parity_alternative?.name || '')}</td><td><span class="badge badge-success">${escHtml(r.status)}</span></td><td>${escHtml(r.last_verified)}</td></tr>`).join("")}
                        </tbody>
                    </table>
                </div>
            </div>
        `;
    }).catch(err => {
        el.innerHTML = `<div style="color:var(--danger-color);">Error loading governance telemetry: ${escHtml(err.message || err)}</div>`;
    });
}

let facultyQuestionSummaryCache = [];
let currentFacultyQbModuleId = null;
let currentFacultyQbAuditFilter = "all";
let currentFacultyQuestionsMap = {};

function loadFacultyQuestionAuditStudio(selectedModuleId = null, auditFilter = "all") {
    const container = document.getElementById("facultyQuestionBankContainer");
    if (!container) return;
    currentFacultyQbAuditFilter = auditFilter;
    container.innerHTML = "Loading module exam question audit summary...";

    fetch("/api/v1/assessments/faculty/question-audit-summary", {
        headers: { "X-User-Id": currentUserId }
    })
    .then(async r => {
        if (r.status === 403) {
            container.innerHTML = `<div class="banner-pilot" style="border-left-color:var(--danger-color);">Access denied: Faculty role required.</div>`;
            return null;
        }
        return r.json();
    })
    .then(res => {
        if (!res) return;
        facultyQuestionSummaryCache = res.data || [];
        if (facultyQuestionSummaryCache.length === 0) {
            container.innerHTML = `<div class="card">No published modules found.</div>`;
            return;
        }
        const targetModId = selectedModuleId || currentFacultyQbModuleId || facultyQuestionSummaryCache[0].module_id;
        currentFacultyQbModuleId = targetModId;

        container.innerHTML = `
            <div class="card" style="margin-bottom:1rem; background:#f8fafc;">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.75rem;">
                    <div style="display:flex; gap:0.65rem; flex-wrap:wrap; align-items:center;">
                        <div>
                            <label style="font-size:0.75rem; font-weight:700; display:block; color:#334155;">Select Module to Audit / Edit:</label>
                            <select id="fqModuleSelect" class="form-control" style="min-width:290px; font-size:0.82rem;" onchange="loadFacultyModuleQuestions(this.value, document.getElementById('fqAuditFilterSelect').value)">
                                ${facultyQuestionSummaryCache.map(m => `
                                    <option value="${escHtml(m.module_id)}" ${m.module_id === targetModId ? 'selected' : ''}>
                                        [${escHtml(m.module_code)}] ${escHtml(m.module_title)} (${m.audited_approved}/${m.total} Audited)
                                    </option>
                                `).join("")}
                            </select>
                        </div>
                        <div>
                            <label style="font-size:0.75rem; font-weight:700; display:block; color:#334155;">Audit Filter:</label>
                            <select id="fqAuditFilterSelect" class="form-control" style="font-size:0.82rem;" onchange="loadFacultyModuleQuestions(document.getElementById('fqModuleSelect').value, this.value)">
                                <option value="all" ${auditFilter === 'all' ? 'selected' : ''}>All Questions</option>
                                <option value="unreviewed" ${auditFilter === 'unreviewed' ? 'selected' : ''}>Unreviewed</option>
                                <option value="audited_approved" ${auditFilter === 'audited_approved' ? 'selected' : ''}>Audited Approved</option>
                                <option value="needs_revision" ${auditFilter === 'needs_revision' ? 'selected' : ''}>Needs Revision</option>
                            </select>
                        </div>
                    </div>
                    <button class="btn btn-primary btn-sm" onclick="openFacultyQuestionModal(document.getElementById('fqModuleSelect').value, null)">
                        ➕ Add New Exam Question
                    </button>
                </div>
            </div>
            <div id="facultyModuleQuestionsList">Loading module questions...</div>
        `;
        loadFacultyModuleQuestions(targetModId, auditFilter);
    })
    .catch(err => {
        container.innerHTML = `<div style="color:#dc2626;">Error loading Question Audit Studio: ${escHtml(err.message || err)}</div>`;
    });
}

function loadFacultyModuleQuestions(moduleId, auditFilter = "all") {
    currentFacultyQbModuleId = moduleId;
    currentFacultyQbAuditFilter = auditFilter;
    const listEl = document.getElementById("facultyModuleQuestionsList");
    if (!listEl) return;
    listEl.innerHTML = "Loading questions...";

    fetch(`/api/v1/assessments/faculty/modules/${moduleId}/questions?audit_status=${encodeURIComponent(auditFilter)}&include_inactive=true`, {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        const qs = res.data || [];
        const meta = res.meta || {};
        currentFacultyQuestionsMap = {};
        qs.forEach(q => { currentFacultyQuestionsMap[q.id] = q; });

        const headerHtml = `
            <div style="display:flex; gap:0.5rem; flex-wrap:wrap; margin-bottom:0.85rem; align-items:center;">
                <span class="badge badge-info">Total: ${meta.total || 0}</span>
                <span class="badge badge-success">Active: ${meta.active || 0}</span>
                <span class="badge badge-success">✅ Audited: ${meta.audited_approved || 0}</span>
                <span class="badge badge-warning">⏳ Unreviewed: ${meta.unreviewed || 0}</span>
                <span class="badge badge-danger">🚩 Revision: ${meta.needs_revision || 0}</span>
            </div>
        `;

        if (qs.length === 0) {
            listEl.innerHTML = headerHtml + `<div class="card">No questions match this filter.</div>`;
            return;
        }

        listEl.innerHTML = headerHtml + qs.map((q, idx) => {
            const auditBadge = q.audit_status === "audited_approved"
                ? `<span class="badge badge-success">✅ Audited Approved</span>`
                : (q.audit_status === "needs_revision"
                    ? `<span class="badge badge-danger">🚩 Needs Revision</span>`
                    : `<span class="badge badge-warning">⏳ Unreviewed</span>`);
    return `
                <div class="card" style="margin-bottom:0.85rem; border-left:4px solid ${q.is_active ? (q.audit_status === 'audited_approved' ? '#16a34a' : '#f59e0b') : '#94a3b8'}; opacity:${q.is_active ? '1' : '0.72'};">
                    <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.4rem;">
                        <div style="display:flex; gap:0.35rem; flex-wrap:wrap; align-items:center;">
                            <strong>Q${idx + 1}.</strong>
                            ${auditBadge}
                            <span class="badge badge-info">${escHtml(q.question_type)}</span>
                            <span class="badge badge-info" style="background:#f5f3ff; color:#5b21b6; border-color:#ddd6fe;">🤖 ${escHtml(q.tool_focus)}</span>
                            <span style="font-size:0.72rem; color:#64748b;">v${q.version} &middot; ${q.is_active ? 'Active in Exam Pool' : 'Deactivated'}</span>
                        </div>
                        <div style="display:flex; gap:0.35rem; flex-wrap:wrap;">
                            <button class="btn btn-outline btn-sm" style="color:#166534; border-color:#86efac; font-size:0.72rem;" onclick="auditFacultyQuestion('${q.id}', 'audited_approved')">✅ Approve</button>
                            <button class="btn btn-outline btn-sm" style="color:#b91c1c; border-color:#fca5a5; font-size:0.72rem;" onclick="auditFacultyQuestion('${q.id}', 'needs_revision')">🚩 Flag</button>
                            <button class="btn btn-outline btn-sm" style="font-size:0.72rem;" onclick="openFacultyQuestionModal('${moduleId}', '${q.id}')">✏️ Edit</button>
                            <button class="btn btn-outline btn-sm" style="font-size:0.72rem;" onclick="toggleFacultyQuestionActive('${q.id}', ${!q.is_active})">${q.is_active ? '⏸ Deactivate' : '▶ Activate'}</button>
                        </div>
                    </div>
                    <div style="font-weight:700; font-size:0.86rem; color:#0f172a; margin-bottom:0.45rem;">${escHtml(q.question)}</div>
                    <div style="display:flex; flex-direction:column; gap:0.25rem; font-size:0.79rem; margin-bottom:0.45rem;">
                        ${(q.options || []).map((opt, oi) => {
                            const isAns = opt.trim() === (q.correct_answer || "").trim();
    return `<div style="padding:3px 8px; border-radius:5px; background:${isAns ? '#f0fdf4' : '#f8fafc'}; border:1px solid ${isAns ? '#86efac' : '#e2e8f0'}; color:${isAns ? '#166534' : '#334155'}; font-weight:${isAns ? '700' : '400'};">${isAns ? '✓ ' : ''}${String.fromCharCode(65 + oi)}. ${escHtml(opt)}</div>`;
                        }).join("")}
                    </div>
                    <div style="font-size:0.76rem; color:#475569;"><strong>Explanation:</strong> ${escHtml(q.explanation || '')}</div>
                    ${q.audit_notes ? `<div style="font-size:0.75rem; color:#92400e; margin-top:3px;"><strong>Audit Note:</strong> ${escHtml(q.audit_notes)}</div>` : ""}
                </div>
            `;
        }).join("");
    });
}

function openFacultyQuestionModal(moduleId, questionId = null) {
    const q = questionId ? currentFacultyQuestionsMap[questionId] : null;
    document.getElementById("fqModuleId").value = moduleId;
    document.getElementById("fqEditQuestionId").value = q ? q.id : "";
    document.getElementById("fqModalTitle").textContent = q ? "✏️ Edit Exam Question" : "➕ Add New Exam Question";
    document.getElementById("fqQuestionType").value = q?.question_type || "concept_mastery";
    document.getElementById("fqDifficulty").value = q?.difficulty || "applied";
    document.getElementById("fqToolFocus").value = q?.tool_focus || "Applied Lab";
    document.getElementById("fqQuestionText").value = q?.question || "";
    const opts = q?.options || ["", "", "", ""];
    for (let i = 0; i < 4; i++) {
        document.getElementById(`fqOpt${i}`).value = opts[i] || "";
    }
    let correctIdx = opts.findIndex(o => o.trim() === (q?.correct_answer || "").trim());
    if (correctIdx < 0) correctIdx = 0;
    const radio = document.querySelector(`input[name="fqCorrectIdx"][value="${correctIdx}"]`);
    if (radio) radio.checked = true;
    document.getElementById("fqConceptHint").value = q?.concept_hint || "";
    document.getElementById("fqExplanation").value = q?.explanation || "";
    document.getElementById("fqAuditStatus").value = q?.audit_status || "audited_approved";
    document.getElementById("fqAuditNotes").value = q?.audit_notes || "";
    showModal("facultyQuestionModal");
}

function saveFacultyQuestion() {
    const moduleId = document.getElementById("fqModuleId").value;
    const questionId = document.getElementById("fqEditQuestionId").value;
    const opts = [0, 1, 2, 3].map(i => document.getElementById(`fqOpt${i}`).value.trim()).filter(Boolean);
    const checkedRadio = document.querySelector('input[name="fqCorrectIdx"]:checked');
    const cIdx = checkedRadio ? parseInt(checkedRadio.value, 10) : 0;
    const correctAnswer = document.getElementById(`fqOpt${cIdx}`)?.value.trim() || opts[0] || "";

    const payload = {
        question: document.getElementById("fqQuestionText").value.trim(),
        options: opts,
        correct_answer: correctAnswer,
        explanation: document.getElementById("fqExplanation").value.trim(),
        concept_hint: document.getElementById("fqConceptHint").value.trim(),
        difficulty: document.getElementById("fqDifficulty").value,
        question_type: document.getElementById("fqQuestionType").value,
        tool_focus: document.getElementById("fqToolFocus").value.trim() || "Applied Lab",
        audit_status: document.getElementById("fqAuditStatus").value,
        audit_notes: document.getElementById("fqAuditNotes").value.trim() || null,
    };

    const url = questionId
        ? `/api/v1/assessments/faculty/questions/${questionId}`
        : `/api/v1/assessments/faculty/modules/${moduleId}/questions`;
    const method = questionId ? "PUT" : "POST";

    fetch(url, {
        method,
        headers: { "Content-Type": "application/json", "X-User-Id": currentUserId },
        body: JSON.stringify(payload)
    })
    .then(async r => {
        const res = await r.json();
        if (!r.ok) throw new Error(res.detail || "Unable to save question");
        return res;
    })
    .then(() => {
        closeModal("facultyQuestionModal");
        loadFacultyModuleQuestions(moduleId, currentFacultyQbAuditFilter);
    })
    .catch(err => alert(err.message || err));
}

function auditFacultyQuestion(questionId, auditStatus) {
    let notes = null;
    if (auditStatus === "needs_revision") {
        notes = prompt("Enter revision note explaining what needs fixing in this question:");
        if (notes === null) return;
    }
    fetch(`/api/v1/assessments/faculty/questions/${questionId}/audit`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-User-Id": currentUserId },
        body: JSON.stringify({ audit_status: auditStatus, audit_notes: notes })
    })
    .then(async r => {
        const res = await r.json();
        if (!r.ok) throw new Error(res.detail || "Audit update failed");
        loadFacultyModuleQuestions(currentFacultyQbModuleId, currentFacultyQbAuditFilter);
    })
    .catch(err => alert(err.message || err));
}

function toggleFacultyQuestionActive(questionId, isActive) {
    fetch(`/api/v1/assessments/faculty/questions/${questionId}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json", "X-User-Id": currentUserId },
        body: JSON.stringify({ is_active: Boolean(isActive) })
    })
    .then(async r => {
        const res = await r.json();
        if (!r.ok) throw new Error(res.detail || "Toggle failed");
        loadFacultyModuleQuestions(currentFacultyQbModuleId, currentFacultyQbAuditFilter);
    })
    .catch(err => alert(err.message || err));
}

function loadFacultyToolEvidenceQueue() {
    const container = document.getElementById("facultyToolEvidenceContainer");
    if (!container) return;
    container.innerHTML = "Loading student AI tool lab proof-of-work queue...";

    fetch("/api/v1/assessments/faculty/evidence-queue", {
        headers: { "X-User-Id": currentUserId }
    })
    .then(async r => {
        if (r.status === 403) {
            container.innerHTML = `<div class="banner-pilot" style="border-left-color:var(--danger-color);">Access denied: Faculty role required.</div>`;
            return null;
        }
        return r.json();
    })
    .then(res => {
        if (!res) return;
        const items = res.data || [];
        const pendingCount = res.meta?.pending_count ?? items.filter(i => i.evidence_status === "submitted").length;
        const tabBtn = document.getElementById("facTabToolsBtn");
        if (tabBtn) {
            tabBtn.textContent = `🤖 AI Tool Lab Verification Queue (${pendingCount} Pending)`;
        }
        if (items.length === 0) {
            container.innerHTML = `<div class="card"><p style="color:var(--text-muted); margin:0;">No student AI Tool Lab proof-of-work submissions recorded yet. Students must submit deliverable URL, prompt logs, and bug fixes here before unlocking exams.</p></div>`;
            return;
        }

        container.innerHTML = items.map(item => `
            <div class="card" style="margin-bottom:1rem; border-left:4px solid ${item.evidence_status === 'faculty_verified' ? '#16a34a' : (item.evidence_status === 'needs_revision' ? '#dc2626' : '#0284c7')};">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:0.5rem; margin-bottom:0.5rem;">
                    <div>
                        <span class="badge ${item.evidence_status === 'faculty_verified' ? 'badge-success' : (item.evidence_status === 'needs_revision' ? 'badge-danger' : 'badge-warning')}">
                            ${item.evidence_status === 'faculty_verified' ? '✅ Faculty Verified' : (item.evidence_status === 'needs_revision' ? '↩ Revision Requested' : '⏳ Pending Faculty Audit')}
                        </span>
                        <span class="badge badge-info">${escHtml(item.module_code)}: ${escHtml(item.module_title)}</span>
                        ${item.suspiciously_fast_flag ? `<span class="badge badge-danger" title="Student completed exam in under 10 seconds">⚡ Fast Exam Alert</span>` : ""}
                        ${item.flagged_for_mentor ? `<span class="badge badge-danger">🚨 3+ Failed Attempts — Needs Coaching</span>` : ""}
                    </div>
                    <div style="font-size:0.78rem; color:#475569; font-weight:600;">
                        Auto-Audit Score: <strong>${item.evidence_score || 0}/100</strong> &middot; ${item.hours_spent}h logged
                        ${item.quiz_score_last !== null ? ` &middot; Exam: <strong>${item.quiz_score_last}%</strong> (${item.attempt_count} tries)` : ""}
                    </div>
                </div>

                <h4 style="margin:0.2rem 0;">${escHtml(item.student_name)} <span style="font-weight:400; color:#64748b; font-size:0.84rem;">(${escHtml(item.institutional_id)}) &middot; ${escHtml(item.track_name)}</span></h4>
                <div style="font-size:0.82rem; margin:0.35rem 0;">
                    <strong>🤖 AI Tool Used:</strong> <span class="badge badge-info">${escHtml(item.tool_used)}</span>
                    &nbsp;|&nbsp;
                    <strong>🔗 Deliverable:</strong> <a href="${escHtml(item.artifact_url)}" target="_blank" rel="noopener">${escHtml(item.artifact_url)}</a>
                </div>

                <details style="margin-top:0.5rem; background:#f8fafc; border:1px solid #e2e8f0; border-radius:6px; padding:0.55rem 0.75rem; font-size:0.79rem;">
                    <summary style="cursor:pointer; font-weight:700; color:#0f172a;">Inspect Prompt Log, Bug Caught &amp; Verification Output</summary>
                    <div style="margin-top:0.5rem; display:flex; flex-direction:column; gap:0.45rem;">
                        <div><strong>Prompt Recipe Used:</strong><div style="background:white; padding:0.4rem; border:1px solid #cbd5e1; border-radius:4px; white-space:pre-wrap; margin-top:2px;">${escHtml(item.prompt_log)}</div></div>
                        <div><strong>Bug / Hallucination Caught &amp; Reflection:</strong><div style="background:white; padding:0.4rem; border:1px solid #cbd5e1; border-radius:4px; white-space:pre-wrap; margin-top:2px;">${escHtml(item.reflection_and_bug_fix)}</div></div>
                        <div><strong>Terminal / Metric Proof:</strong><pre style="background:#0f172a; color:#e2e8f0; padding:0.45rem; border-radius:4px; white-space:pre-wrap; margin:2px 0 0 0; font-size:0.75rem;">${escHtml(item.output_snippet)}</pre></div>
                    </div>
                </details>

                <div style="display:flex; gap:0.5rem; margin-top:0.75rem; flex-wrap:wrap;">
                    <button class="btn btn-primary btn-sm" onclick="reviewFacultyToolEvidence('${item.progress_id}', 'verify')">
                        ✅ Verify Tool Proficiency (Skill Passport)
                    </button>
                    <button class="btn btn-outline btn-sm" style="color:var(--danger-color); border-color:var(--danger-color);" onclick="reviewFacultyToolEvidence('${item.progress_id}', 'request_revision')">
                        ↩ Request Revision (Re-open Lab)
                    </button>
                    ${item.cooldown_active || item.flagged_for_mentor ? `
                        <button class="btn btn-outline btn-sm" style="color:#b45309; border-color:#f59e0b;" onclick="resetStudentQuizCooldown('${item.module_id}', '${item.student_id}')">
                            🔓 Reset Exam Cooldown After Coaching
                        </button>
                    ` : ""}
                </div>
            </div>
        `).join("");
    })
    .catch(err => {
        container.innerHTML = `<div style="color:#dc2626;">Error loading AI tool evidence queue: ${escHtml(err.message || err)}</div>`;
    });
}

function reviewFacultyToolEvidence(progressId, decision) {
    let feedback = "Verified genuine AI tool prompt workflow, human verification fixes, and working deliverable.";
    if (decision === "request_revision") {
        feedback = prompt("Enter constructive revision instructions for the student (required, min 10 chars):", "Please link your specific PR/notebook showing how you caught the AI bug and paste full test coverage output.");
        if (!feedback || feedback.trim().length < 10) return;
    }

    fetch(`/api/v1/assessments/faculty/evidence/${progressId}/review`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({ decision: decision, feedback: feedback })
    })
    .then(async r => {
        const res = await r.json();
        if (!r.ok) throw new Error(res.detail || "Review failed");
        alert(res.message || "Audit recorded!");
        loadFacultyToolEvidenceQueue();
    })
    .catch(err => alert("Audit error: " + (err.message || err)));
}

function resetStudentQuizCooldown(moduleId, studentId) {
    fetch(`/api/v1/assessments/faculty/modules/${moduleId}/reset-cooldown/${studentId}`, {
        method: "POST",
        headers: { "X-User-Id": currentUserId }
    })
    .then(async r => {
        const res = await r.json();
        if (!r.ok) throw new Error(res.detail || "Reset failed");
        alert(res.message || "Cooldown reset!");
        loadFacultyToolEvidenceQueue();
    })
    .catch(err => alert("Cooldown reset error: " + (err.message || err)));
}

function loadFacultyReviewQueue() {
    loadFacultyToolEvidenceQueue();
    fetch("/api/v1/reviews", {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => {
        if (r.status === 403) {
            document.getElementById("facultyQueueContainer").innerHTML = `
                <div class="banner-pilot" style="border-left-color:var(--danger-color);">
                    <strong>Access Denied:</strong> Your current role does not have Faculty Assessor or Department Validator privileges. Switch role above to test.
                </div>
            `;
            return null;
        }
        return r.json();
    })
    .then(res => {
        if (!res) return;
        const container = document.getElementById("facultyQueueContainer");
        container.innerHTML = "";

        if (res.data.length === 0) {
            container.innerHTML = `<p style="color:var(--text-muted); padding:1rem 0;">No pending flagged cases or audit samples in review queue.</p>`;
            return;
        }

        res.data.forEach(c => {
            const card = document.createElement("div");
            card.className = "card";
            card.style.marginBottom = "1rem";
            card.innerHTML = `
                <div class="card-meta">
                    <span class="badge ${c.trigger_type === 'flagged' ? 'badge-danger' : 'badge-info'}">Trigger: ${c.trigger_type}</span>
                    <span class="badge badge-warning">Case Status: ${c.status}</span>
                </div>
                <h4>Student: ${c.student_project?.student_name} (${c.student_project?.institutional_id})</h4>
                <p style="font-size:0.85rem; color:var(--text-muted);"><strong>Project:</strong> ${c.student_project?.title}</p>
                <p style="font-size:0.85rem; color:var(--text-muted); margin:0.35rem 0;"><strong>Submission Summary:</strong> ${c.submission?.summary}</p>
                <p style="font-size:0.85rem; color:var(--danger-color);"><strong>Review Note / Flag:</strong> ${c.submission?.flag_reason || "Sampled for quality audit"}</p>
                
                <div style="display:flex; gap:0.5rem; margin-top:1rem; flex-wrap:wrap;">
                    <button class="btn btn-primary btn-sm" style="background:#4f46e5; border-color:#4f46e5;" onclick="openAiRubricEvaluator('${c.case_id}')">
                        ✨ 1-Click AI Rubric Evaluator
                    </button>
                    <button class="btn btn-outline btn-sm" onclick="signOffCompetency('${c.student_project?.id}', 'competent')">Sign-Off Competent</button>
                    <button class="btn btn-outline btn-sm" style="color:var(--danger-color); border-color:var(--danger-color);" onclick="signOffCompetency('${c.student_project?.id}', 'needs_improvement')">Needs Improvement (14-day Window)</button>
                </div>
            `;
            container.appendChild(card);
        });
    });
}

function signOffCompetency(projectId, decision) {
    const statement = prompt("Enter competency statement for verification record:", "Demonstrates independent problem formulation and verified AI tool application.");
    if (!statement) return;

    fetch(`/api/v1/competency-decisions?project_id=${projectId}`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({
            decision: decision,
            competency_statement: statement,
            rubric_version: 1
        })
    })
    .then(r => r.json())
    .then(res => {
        alert(`Competency decision recorded: ${decision}`);
        loadFacultyReviewQueue();
    });
}

function triggerAuditSample() {
    fetch("/api/v1/reviews/sample-audit?cohort_id=cohort-sem3-pilot", {
        method: "POST",
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        alert(res.data.message);
        loadFacultyReviewQueue();
    });
}

// 7. Student Club Console
function loadClubTasks() {
    fetch("/api/v1/club/tasks", {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => {
        if (r.status === 403) {
            document.getElementById("clubTasksList").innerHTML = `
                <div class="banner-pilot" style="border-left-color:var(--danger-color);">
                    <strong>Access Denied:</strong> Only Student Club members and Hub Coordinators can access this operations board.
                </div>
            `;
            return null;
        }
        return r.json();
    })
    .then(res => {
        if (!res) return;
        const container = document.getElementById("clubTasksList");
        container.innerHTML = "";

        res.data.forEach(t => {
            const card = document.createElement("div");
            card.className = "card";
            card.innerHTML = `
                <div class="card-meta">
                    <span class="badge badge-info">${t.team.replace('_', ' ').toUpperCase()}</span>
                    <span class="badge ${t.status === 'completed' ? 'badge-success' : 'badge-warning'}">${t.status}</span>
                </div>
                <h4 class="card-title" style="font-size:1rem;">${t.title}</h4>
                <p style="font-size:0.85rem; color:var(--text-muted); margin-bottom:0.75rem;">${t.description}</p>
                <div style="font-size:0.8rem; color:var(--text-light);">
                    <strong>Assigned:</strong> ${t.assigned_to}
                </div>
            `;
            container.appendChild(card);
        });
    });
}

// 8. TIL Operations & Analytics
function loadOperationsDashboard() {
    fetch("/api/v1/operations/analytics", {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => {
        if (r.status === 403) {
            document.getElementById("operationsAnalyticsContainer").innerHTML = `
                <div class="banner-pilot" style="border-left-color:var(--danger-color);">
                    <strong>Access Denied:</strong> Platform Administrator or Academic Authority privileges required.
                </div>
            `;
            return null;
        }
        return r.json();
    })
    .then(res => {
        if (!res) return;
        const d = res.data;
        const container = document.getElementById("operationsAnalyticsContainer");
        
        container.innerHTML = `
            <div class="grid-3" style="margin-bottom:1.5rem;">
                <div class="card">
                    <h4 style="font-size:0.85rem; color:var(--text-light); text-transform:uppercase;">Pilot Enrollment Target</h4>
                    <div style="font-size:2rem; font-weight:700; margin:0.5rem 0; color:var(--primary-color);">
                        ${d.enrollment.current_active_students} / ${d.enrollment.pilot_target}
                    </div>
                    <p style="font-size:0.8rem; color:var(--text-muted);">Semester 3 AI/ML Pilot Group</p>
                </div>
                
                <div class="card">
                    <h4 style="font-size:0.85rem; color:var(--text-light); text-transform:uppercase;">Routine Automation Rate</h4>
                    <div style="font-size:2rem; font-weight:700; margin:0.5rem 0; color:var(--success-color);">
                        ${d.kpi_metrics.routine_automation_rate.measured}%
                    </div>
                    <p style="font-size:0.8rem; color:var(--text-muted);">Target: >= ${d.kpi_metrics.routine_automation_rate.target}%</p>
                </div>

                <div class="card">
                    <h4 style="font-size:0.85rem; color:var(--text-light); text-transform:uppercase;">Incremental Allowance Spend</h4>
                    <div style="font-size:2rem; font-weight:700; margin:0.5rem 0; color:var(--info-color);">
                        ₹${d.financials.recorded_spend_inr}
                    </div>
                    <p style="font-size:0.8rem; color:var(--text-muted);">Provisional Allowance: ₹${d.financials.provisional_pilot_allowance_inr}</p>
                </div>
            </div>

            <div class="card" style="margin-bottom:1.5rem;">
                <h4 style="margin-bottom:1rem;">Pilot KPI Health & Target Verification</h4>
                <div class="table-responsive">
                    <table>
                        <thead>
                            <tr><th>Proposed Metric</th><th>Target</th><th>Current Measured</th><th>Status</th></tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>Milestone Completion Rate</td>
                                <td>>= ${d.kpi_metrics.milestone_completion_rate.target}%</td>
                                <td>${d.kpi_metrics.milestone_completion_rate.measured}%</td>
                                <td><span class="badge ${d.kpi_metrics.milestone_completion_rate.target_met ? 'badge-success' : 'badge-warning'}">${d.kpi_metrics.milestone_completion_rate.target_met ? 'On Track' : 'Needs Focus'}</span></td>
                            </tr>
                            <tr>
                                <td>Verified Competency Rate</td>
                                <td>>= ${d.kpi_metrics.verified_competency_rate.target}%</td>
                                <td>${d.kpi_metrics.verified_competency_rate.measured}%</td>
                                <td><span class="badge ${d.kpi_metrics.verified_competency_rate.target_met ? 'badge-success' : 'badge-info'}">${d.kpi_metrics.verified_competency_rate.target_met ? 'Achieved' : 'In Progress'}</span></td>
                            </tr>
                            <tr>
                                <td>Routine Automation Transactions</td>
                                <td>>= ${d.kpi_metrics.routine_automation_rate.target}%</td>
                                <td>${d.kpi_metrics.routine_automation_rate.measured}%</td>
                                <td><span class="badge badge-success">Target Met</span></td>
                            </tr>
                            <tr>
                                <td>Sampled Human-AI Audit Agreement</td>
                                <td>>= ${d.kpi_metrics.sampled_audit_agreement.target}%</td>
                                <td>${d.kpi_metrics.sampled_audit_agreement.measured}%</td>
                                <td><span class="badge badge-success">Target Met</span></td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>

            <div class="card">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1rem;">
                    <h4>Moodle Integration Adapter (Local Mock Sandbox)</h4>
                    <button class="btn btn-outline btn-sm" onclick="triggerMoodleSync()">Trigger Idempotent Sync</button>
                </div>
                <p style="font-size:0.85rem; color:var(--text-muted); margin-bottom:0.5rem;">
                    Status: <span class="badge badge-success">Healthy (Mock Sandbox)</span> | Zero direct database writes. Idempotent synchronization.
                </p>
                <div id="moodleSyncStatusDetails" style="font-size:0.8rem; color:var(--text-light);">
                    Ready for reconciliation testing.
                </div>
            </div>
        `;
    });
}

function triggerMoodleSync() {
    fetch("/api/v1/integrations/moodle/sync", {
        method: "POST",
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        alert(res.data.message);
        document.getElementById("moodleSyncStatusDetails").innerHTML = `
            <strong>Last Sync ID:</strong> ${res.data.id} | Reconciled at: ${new Date(res.data.reconciled_at).toLocaleTimeString()}
        `;
    });
}

// ═════════════════════════════════════════════════════════════════════════════
// 8. ACCREDITATION & PLACEMENT MATRIX CONTROLLER
// ═════════════════════════════════════════════════════════════════════════════
function switchAccreditationSubtab(tab) {
    const placementPanel = document.getElementById("placementTalentPanel");
    const accreditationPanel = document.getElementById("accreditationPanel");
    const placementBtn = document.getElementById("subtabPlacementBtn");
    const accreditationBtn = document.getElementById("subtabAccreditationBtn");

    if (!placementPanel || !accreditationPanel) return;

    if (tab === "placement") {
        placementPanel.style.display = "block";
        accreditationPanel.style.display = "none";
        if (placementBtn) placementBtn.className = "btn btn-primary btn-sm";
        if (accreditationBtn) accreditationBtn.className = "btn btn-outline btn-sm";
        loadPlacementTalentRoster();
    } else {
        placementPanel.style.display = "none";
        accreditationPanel.style.display = "block";
        if (placementBtn) placementBtn.className = "btn btn-outline btn-sm";
        if (accreditationBtn) accreditationBtn.className = "btn btn-primary btn-sm";
        loadAccreditationMatrix();
    }
}

function loadAccreditationAndPlacement() {
    switchAccreditationSubtab("placement");
}

function loadPlacementTalentRoster() {
    const container = document.getElementById("placementTableContainer");
    if (!container) return;

    fetch("/api/v1/operations/placement/talent-matrix")
        .then(r => r.json())
        .then(res => {
            const list = res.data;
            container.innerHTML = `
                <div class="table-responsive">
                    <table>
                        <thead>
                            <tr>
                                <th>Candidate Name</th>
                                <th>Department & Track</th>
                                <th>Readiness Tier</th>
                                <th>Competency Score</th>
                                <th>Active / Verified Project</th>
                                <th>Verified Skills</th>
                                <th>Recruiter Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${list.map(s => `
                                <tr>
                                    <td>
                                        <strong>${s.name}</strong>
                                        <div style="font-size:0.75rem; color:var(--text-muted);">${s.student_id}</div>
                                    </td>
                                    <td>
                                        <div style="font-weight:500;">${s.department}</div>
                                        <div style="font-size:0.75rem; color:#1a56a0;">${s.primary_track}</div>
                                    </td>
                                    <td>
                                        <span class="badge ${s.readiness_badge.includes('Job-Ready') ? 'badge-success' : 'badge-info'}" style="font-size:0.78rem;">
                                            ${s.readiness_badge}
                                        </span>
                                    </td>
                                    <td>
                                        <strong style="color:var(--primary-color); font-size:1.05rem;">${s.competency_score}%</strong>
                                        <div style="font-size:0.72rem; color:var(--text-muted);">${s.verified_modules_count} Modules Done</div>
                                    </td>
                                    <td>
                                        <div style="font-size:0.85rem; font-weight:600;">${s.selected_project}</div>
                                        <span class="badge badge-info" style="font-size:0.7rem;">Level ${s.project_level}</span>
                                    </td>
                                    <td>
                                        <div style="display:flex; gap:0.25rem; flex-wrap:wrap; max-width:220px;">
                                            ${s.top_skills.map(sk => `<span style="background:#e0f2fe; color:#0369a1; padding:1px 6px; border-radius:4px; font-size:0.72rem;">${sk}</span>`).join("")}
                                        </div>
                                    </td>
                                    <td>
                                        <button class="btn btn-primary btn-sm" onclick="alert('Interview invitation routed to ${s.name} via JDCOEM Training & Placement Cell!')">
                                            Request Interview
                                        </button>
                                        <div style="margin-top:4px;">
                                            <a href="${s.github_portfolio}" target="_blank" rel="noopener" style="font-size:0.75rem; color:#1a56a0; text-decoration:none;">View Portfolio &rarr;</a>
                                        </div>
                                    </td>
                                </tr>
                            `).join("")}
                        </tbody>
                    </table>
                </div>
            `;
        });
}

function loadAccreditationMatrix() {
    const container = document.getElementById("copoTableContainer");
    if (!container) return;

    fetch("/api/v1/operations/accreditation/copo-matrix")
        .then(r => r.json())
        .then(res => {
            const list = res.data;
            container.innerHTML = `
                <div class="card" style="margin-bottom:1.5rem; background:#f0fdf4; border-color:#bbf7d0;">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                        <div>
                            <strong style="color:#166534; font-size:1.05rem;">Overall Institutional Attainment Index: ${res.overall_attainment_average}%</strong>
                            <div style="font-size:0.85rem; color:#15803d; margin-top:2px;">
                                All 5 core Course Outcomes (COs) comfortably exceed the NBA autonomous accreditation threshold benchmark of 70.0%.
                            </div>
                        </div>
                        <span class="badge badge-success" style="font-size:0.85rem; padding:6px 12px;">NBA / NAAC Target Met</span>
                    </div>
                </div>

                <div class="table-responsive">
                    <table>
                        <thead>
                            <tr>
                                <th>CO Code</th>
                                <th>Course Outcome Description</th>
                                <th>Mapped Program Outcomes (POs)</th>
                                <th>Correlation</th>
                                <th>Target %</th>
                                <th>Current Attainment</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${list.map(c => `
                                <tr>
                                    <td><strong>${c.co_code}</strong></td>
                                    <td style="font-size:0.85rem; max-width:320px;">${c.co_statement}</td>
                                    <td>
                                        ${c.mapped_pos.map(po => `<span style="background:#f1f5f9; padding:2px 6px; border-radius:4px; font-size:0.72rem; display:inline-block; margin:1px;">${po}</span>`).join("")}
                                    </td>
                                    <td style="text-align:center;">
                                        <span class="badge badge-info" style="font-size:0.75rem;">Level ${c.correlation_level}</span>
                                    </td>
                                    <td>${c.target_attainment}%</td>
                                    <td>
                                        <strong style="color:#166534; font-size:0.95rem;">${c.current_attainment}%</strong>
                                    </td>
                                    <td>
                                        <span class="badge badge-success" style="font-size:0.75rem;">${c.status}</span>
                                    </td>
                                </tr>
                            `).join("")}
                        </tbody>
                    </table>
                </div>
            `;
        });
}

function exportPlacementRoster() {
    fetch("/api/v1/operations/placement/talent-matrix")
        .then(r => r.json())
        .then(res => {
            const list = res.data;
            let csv = "Student ID,Candidate Name,Department,Primary Track,Readiness Stage,Competency Score,Verified Project,Top Skills,Portfolio URL\n";
            list.forEach(s => {
                csv += `"${s.student_id}","${s.name}","${s.department}","${s.primary_track}","${s.readiness_stage}","${s.competency_score}%","${s.selected_project}","${s.top_skills.join('; ')}","${s.github_portfolio}"\n`;
            });
            const blob = new Blob([csv], { type: "text/csv" });
            const url = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = `JDCOEM_Placement_Talent_Roster_${new Date().toISOString().slice(0,10)}.csv`;
            a.click();
        });
}

// ═════════════════════════════════════════════════════════════════════════════
// 9. STUDENT SELF-SUFFICIENCY MODALS & TOOLS
// ═════════════════════════════════════════════════════════════════════════════
function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) modal.style.display = "none";
}

function showModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) modal.style.display = "flex";
}

let activeScaffoldContent = "";

function showScaffoldModal(title, domain, tools, problem) {
    const modal = document.getElementById("scaffoldModal");
    const titleEl = document.getElementById("scaffoldModalTitle");
    const bodyEl = document.getElementById("scaffoldModalBody");

    if (titleEl) titleEl.textContent = `🚀 Starter Scaffold: ${title}`;

    activeScaffoldContent = `# Project / Lab Scaffold: ${title}
# Domain: ${domain} | Recommended Tools: ${tools}

## Problem Overview:
${problem}

## Recommended Architecture & Folder Layout:
\`\`\`
project-root/
├── app/
│   ├── main.py              # Application entry point & API routes
│   ├── config.py            # Environment & security configurations
│   ├── services/            # Core business logic & AI orchestration
│   └── models/              # Data schemas & database entities
├── tests/
│   ├── conftest.py          # Pytest fixtures & mock dependencies
│   └── test_core.py         # Automated unit test suite (>80% coverage)
├── docs/
│   ├── architecture.png     # System design diagram
│   └── ai_prompts_log.md    # Verified Copilot/Cursor prompt history
├── Dockerfile               # Production containerization
├── requirements.txt         # Pinned production dependencies
└── README.md                # Problem statement, setup, & evidence links
\`\`\`

## Ready-to-Paste AI Prompt for Cursor / GitHub Copilot:
"You are a Senior Principal Software Architect and Systems Engineer assisting a student at JD College of Engineering and Management (Autonomous).
We are building '${title}'.
Key Requirements:
1. Adhere to clean modular separation between service layer and controllers.
2. Implement robust input validation with schemas (Pydantic / Zod).
3. Include unit test stubs covering happy paths and edge boundary cases.
4. Ensure zero hardcoded credentials and strictly document prompt parameters for submission."
`;

    if (bodyEl) {
        bodyEl.innerHTML = `
            <div style="background:#f1f5f9; padding:0.75rem; border-radius:6px; margin-bottom:1rem; font-size:0.85rem;">
                <strong>Domain:</strong> ${domain} &middot; <strong>Tools:</strong> ${tools || 'Standard AI Stack'}
            </div>
            <p style="color:var(--text-muted); margin-bottom:1rem;">Use this official scaffold and prompt formulation in Cursor, Copilot, or Claude Code to initialize your project with industry best practices:</p>
            <pre style="background:#1e293b; color:#f8fafc; padding:1rem; border-radius:8px; overflow-x:auto; font-size:0.8rem; font-family:monospace; white-space:pre-wrap;">${activeScaffoldContent}</pre>
        `;
    }

    showModal("scaffoldModal");
}

function copyScaffoldContent() {
    if (navigator.clipboard && activeScaffoldContent) {
        navigator.clipboard.writeText(activeScaffoldContent).then(() => {
            alert("Starter scaffold and AI prompt copied to clipboard!");
            closeModal("scaffoldModal");
        });
    } else {
        alert("Scaffold content ready for copying.");
    }
}

// ----------------------------------------------------
// HIGH-IMPACT FEATURES: AI Rubric, Preflight Audit & CIE
// ----------------------------------------------------

let pendingMilestoneSubmission = null;
let currentRubricDraft = null;

// 1. Export Autonomous Continuous Internal Evaluation (CIE) Marksheet
function exportCieMarksheet() {
    const deptSelect = document.getElementById("hodDeptFilter");
    const semSelect = document.getElementById("hodSemFilter");
    const dept = deptSelect ? deptSelect.value : "AIDS";
    const sem = semSelect && semSelect.value ? semSelect.value : "3";
    const url = `/api/v1/hod/reports/cie-marksheet?format=csv&department_id=${encodeURIComponent(dept)}&semester=${encodeURIComponent(sem)}`;
    window.open(url, "_blank");
}

// 2. Interactive Pre-Submission AI Code Auditor
function showPreflightModal(milestoneId, milestoneTitle) {
    pendingMilestoneSubmission = { milestoneId, milestoneTitle };
    const label = document.getElementById("preflightMilestoneLabel");
    if (label) {
        label.textContent = `Preflight Verification for: ${milestoneTitle}`;
    }
    const urlInput = document.getElementById("preflightUrl");
    const sumInput = document.getElementById("preflightSummary");
    const toolsInput = document.getElementById("preflightTools");
    const outBox = document.getElementById("preflightAuditOutput");
    const btnSubmit = document.getElementById("btnFinalSubmit");

    if (urlInput) urlInput.value = "https://github.com/jdcoem-student/autonomous-ai-system";
    if (sumInput) sumInput.value = "Implemented modular FastAPI backend with LangChain agent orchestration, automated pytest test suite, and Docker containerization.";
    if (toolsInput) toolsInput.value = "GitHub Copilot, Cursor IDE, LangChain";
    if (outBox) {
        outBox.style.display = "none";
        outBox.innerHTML = "";
    }
    if (btnSubmit) {
        btnSubmit.disabled = true;
        btnSubmit.textContent = "🚀 Submit Milestone to Faculty";
    }

    showModal("preflightModal");
}

function executePreflightAudit() {
    const url = document.getElementById("preflightUrl")?.value.trim();
    const summary = document.getElementById("preflightSummary")?.value.trim();
    const tools = document.getElementById("preflightTools")?.value.trim();
    const outBox = document.getElementById("preflightAuditOutput");
    const btnAudit = document.getElementById("btnRunAudit");
    const btnSubmit = document.getElementById("btnFinalSubmit");

    if (!url) {
        alert("Please provide your deliverable repository or deployment URL.");
        return;
    }
    if (!summary || summary.split(/\s+/).length < 15) {
        alert("Please provide at least 15 words describing your milestone implementation.");
        return;
    }

    if (btnAudit) {
        btnAudit.disabled = true;
        btnAudit.innerHTML = "⏳ Auditing Deliverables with AI Rules Engine...";
    }

    fetch("/api/v1/submissions/pre-flight-check", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({
            milestone_number: 1,
            deliverable_url: url,
            summary: summary,
            ai_tools_used: tools
        })
    })
    .then(r => r.json())
    .then(res => {
        if (btnAudit) {
            btnAudit.disabled = false;
            btnAudit.innerHTML = "⚡ Run Automated AI Preflight Audit";
        }
        if (!res || !res.data) {
            alert("Preflight audit failed: unexpected server response.");
            return;
        }

        const data = res.data;
        if (outBox) {
            outBox.style.display = "block";
            const scoreColor = data.readiness_score >= 80 ? "#16a34a" : (data.readiness_score >= 60 ? "#d97706" : "#dc2626");
            const scoreBg = data.readiness_score >= 80 ? "#dcfce7" : (data.readiness_score >= 60 ? "#fef3c7" : "#fee2e2");

            let checksHtml = data.checks.map(c => {
                let badgeClass = c.status === "pass" ? "badge-success" : (c.status === "warn" ? "badge-warning" : "badge-danger");
                let icon = c.status === "pass" ? "✅" : (c.status === "warn" ? "⚠️" : "❌");
    return `
                    <div style="display:flex; justify-content:space-between; align-items:flex-start; padding:0.4rem 0; border-bottom:1px solid #f1f5f9; gap:0.5rem;">
                        <div>
                            <strong>${icon} ${c.name}:</strong>
                            <div style="color:#64748b; font-size:0.8rem; margin-top:2px;">${c.details}</div>
                        </div>
                        <span class="badge ${badgeClass}" style="text-transform:uppercase; font-size:0.7rem;">${c.status}</span>
                    </div>
                `;
            }).join("");

            let tipsHtml = (data.actionable_tips || []).map(t => `<li style="margin-bottom:0.25rem;">${t}</li>`).join("");

            let vivaHtml = (data.mock_viva_questions || []).map((q, idx) => `
                <div style="background:white; border-left:3px solid #0284c7; padding:0.5rem 0.75rem; border-radius:4px; margin-bottom:0.4rem; font-size:0.82rem; color:#0f172a;">
                    <strong>Q${idx+1}:</strong> ${q}
                </div>
            `).join("");

            outBox.innerHTML = `
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1rem; flex-wrap:wrap; gap:0.5rem;">
                    <div>
                        <span style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.5px; color:#64748b; font-weight:700;">Audit Verdict</span>
                        <h4 style="margin:2px 0 0 0; color:#0f172a;">${data.readiness_level}</h4>
                    </div>
                    <div style="text-align:right;">
                        <span style="background:${scoreBg}; color:${scoreColor}; font-size:1.1rem; font-weight:800; padding:4px 12px; border-radius:6px; border:1px solid ${scoreColor}33;">
                            ${data.readiness_score} / 100
                        </span>
                    </div>
                </div>

                <div style="margin-bottom:1rem;">
                    <div style="font-size:0.78rem; font-weight:700; text-transform:uppercase; color:#64748b; margin-bottom:0.4rem;">Rubric Pre-Check Results</div>
                    <div style="background:white; border:1px solid #e2e8f0; border-radius:6px; padding:0.5rem 0.75rem;">
                        ${checksHtml}
                    </div>
                </div>

                ${tipsHtml ? `
                <div style="margin-bottom:1rem; background:#fffbeb; border:1px solid #fef3c7; border-radius:6px; padding:0.6rem 0.85rem;">
                    <strong style="color:#92400e; font-size:0.8rem; display:block; margin-bottom:0.25rem;">💡 Actionable Remediation Tips:</strong>
                    <ul style="margin:0; padding-left:1.2rem; color:#78350f; font-size:0.8rem;">
                        ${tipsHtml}
                    </ul>
                </div>
                ` : ''}

                <div>
                    <strong style="color:#0369a1; font-size:0.8rem; display:block; margin-bottom:0.35rem;">🎓 Recommended Mock Viva Voce Questions:</strong>
                    ${vivaHtml}
                </div>
            `;

            if (btnSubmit) {
                btnSubmit.disabled = !data.passed_preflight;
                if (data.passed_preflight) {
                    btnSubmit.innerHTML = "🚀 Submit Milestone Deliverables to Faculty";
                } else {
                    btnSubmit.innerHTML = "⚠️ Address Security / Critical Errors Above";
                }
            }
        }
    })
    .catch(err => {
        if (btnAudit) {
            btnAudit.disabled = false;
            btnAudit.innerHTML = "⚡ Run Automated AI Preflight Audit";
        }
        alert("Preflight audit error: " + err);
    });
}

function submitMilestoneFromPreflight() {
    if (!pendingMilestoneSubmission) return;
    const { milestoneId, milestoneTitle } = pendingMilestoneSubmission;
    const url = document.getElementById("preflightUrl")?.value.trim();
    const summary = document.getElementById("preflightSummary")?.value.trim();

    if (!url || !summary) {
        alert("Please complete the repository URL and summary.");
        return;
    }

    const btnSubmit = document.getElementById("btnFinalSubmit");
    if (btnSubmit) {
        btnSubmit.disabled = true;
        btnSubmit.innerHTML = "⏳ Submitting Milestone...";
    }

    fetch("/api/v1/submissions", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({
            milestone_id: milestoneId,
            summary: summary,
            artifacts: [{
                title: `${milestoneTitle} Deliverables`,
                artifact_type: "repo_link",
                storage_url: url
            }]
        })
    })
    .then(r => r.json())
    .then(res => {
        closeModal("preflightModal");
        if (res.data) {
            const d = res.data;
            alert(`🎉 Milestone Deliverable Submitted Successfully!\nAutomated Objective Score: ${d.objective_score}/70.0\nStatus: ${d.status}\n\nYour deliverable is queued for faculty review!`);
            loadStudentWorkspace();
        } else {
            alert("Submission error: " + (res.detail || "Unknown error"));
        }
    })
    .catch(err => {
        alert("Submission failed: " + err);
        if (btnSubmit) {
            btnSubmit.disabled = false;
            btnSubmit.innerHTML = "🚀 Submit Milestone Deliverables to Faculty";
        }
    });
}

// 3. Faculty 1-Click AI Rubric Evaluator
function openAiRubricEvaluator(caseId) {
    const modal = document.getElementById("aiRubricModal");
    const body = document.getElementById("aiRubricModalBody");
    if (!modal || !body) return;

    body.innerHTML = `
        <div style="text-align:center; padding:2rem 1rem;">
            <div style="font-size:2.5rem; margin-bottom:0.5rem;">🤖</div>
            <h4 style="color:#0f172a; margin:0 0 0.5rem 0;">Evaluating Rubric with AI Engine...</h4>
            <p style="color:#64748b; font-size:0.85rem;">Analyzing deliverable code artifacts, prompt traces, secrets hygiene, and architecture against NBA rubrics.</p>
        </div>
    `;
    showModal("aiRubricModal");

    fetch(`/api/v1/reviews/${caseId}/ai-draft-rubric`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        }
    })
    .then(r => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
    })
    .then(res => {
        const d = res.data;
        currentRubricDraft = d;

        const crit = d.criteria_breakdown;
        body.innerHTML = `
            <!-- Top Summary Card -->
            <div style="background:#f1f5f9; border-radius:8px; padding:1rem 1.25rem; margin-bottom:1.25rem; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:1rem;">
                <div>
                    <span style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.5px; color:#64748b; font-weight:700;">Student Candidate</span>
                    <h3 style="margin:2px 0 0 0; font-size:1.1rem; color:#0f172a;">${d.student_name} <span style="font-size:0.85rem; color:#64748b; font-weight:normal;">(${d.roll_no})</span></h3>
                    <div style="font-size:0.82rem; color:#0284c7; margin-top:2px;">Project: ${d.project_title}</div>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.5px; color:#64748b; font-weight:700;">Recommended Mark</div>
                    <div style="display:flex; align-items:baseline; gap:0.4rem; justify-content:flex-end;">
                        <span id="rubricScoreDisplay" style="font-size:1.6rem; font-weight:800; color:#1e3a8a;">${d.total_marks_25}</span>
                        <span style="font-size:0.85rem; color:#64748b;">/ 25 (${d.total_marks_100}/100)</span>
                        <span class="badge badge-success" id="rubricGradeBadge" style="margin-left:0.3rem;">Grade ${d.grade_estimate}</span>
                    </div>
                </div>
            </div>

            <!-- 5 NBA/NAAC Criteria Assessment Sliders -->
            <div style="margin-bottom:1.25rem;">
                <h4 style="font-size:0.92rem; color:#0f172a; margin:0 0 0.75rem 0; display:flex; justify-content:space-between; align-items:center;">
                    <span>📊 Calibrated NBA / NAAC Rubric Criteria (1 to 5)</span>
                    <span style="font-size:0.75rem; color:#64748b; font-weight:normal;">Drag to adjust score with 100% faculty oversight</span>
                </h4>

                <div style="display:flex; flex-direction:column; gap:0.75rem;">
                    <!-- Criterion 1 -->
                    <div style="background:white; border:1px solid #e2e8f0; border-radius:6px; padding:0.75rem 1rem;">
                        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.25rem;">
                            <label style="font-weight:700; font-size:0.82rem; color:#0f172a;">1. Functionality &amp; Working Code (Weight: 20%)</label>
                            <span id="scoreVal_func" style="font-weight:800; color:#0284c7; font-size:0.95rem;">${crit.functionality.score} / 5</span>
                        </div>
                        <input type="range" min="1" max="5" value="${crit.functionality.score}" id="slider_func" style="width:100%;" oninput="updateRubricTotal()">
                        <div style="font-size:0.75rem; color:#64748b; margin-top:2px;">${crit.functionality.comment}</div>
                    </div>

                    <!-- Criterion 2 -->
                    <div style="background:white; border:1px solid #e2e8f0; border-radius:6px; padding:0.75rem 1rem;">
                        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.25rem;">
                            <label style="font-weight:700; font-size:0.82rem; color:#0f172a;">2. Code Quality &amp; Architecture (Weight: 20%)</label>
                            <span id="scoreVal_qual" style="font-weight:800; color:#0284c7; font-size:0.95rem;">${crit.code_quality.score} / 5</span>
                        </div>
                        <input type="range" min="1" max="5" value="${crit.code_quality.score}" id="slider_qual" style="width:100%;" oninput="updateRubricTotal()">
                        <div style="font-size:0.75rem; color:#64748b; margin-top:2px;">${crit.code_quality.comment}</div>
                    </div>

                    <!-- Criterion 3 -->
                    <div style="background:white; border:1px solid #e2e8f0; border-radius:6px; padding:0.75rem 1rem;">
                        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.25rem;">
                            <label style="font-weight:700; font-size:0.82rem; color:#0f172a;">3. AI Tool Application &amp; Prompt Provenance (Weight: 20%)</label>
                            <span id="scoreVal_ai" style="font-weight:800; color:#0284c7; font-size:0.95rem;">${crit.ai_tool_usage.score} / 5</span>
                        </div>
                        <input type="range" min="1" max="5" value="${crit.ai_tool_usage.score}" id="slider_ai" style="width:100%;" oninput="updateRubricTotal()">
                        <div style="font-size:0.75rem; color:#64748b; margin-top:2px;">${crit.ai_tool_usage.comment}</div>
                    </div>

                    <!-- Criterion 4 -->
                    <div style="background:white; border:1px solid #e2e8f0; border-radius:6px; padding:0.75rem 1rem;">
                        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.25rem;">
                            <label style="font-weight:700; font-size:0.82rem; color:#0f172a;">4. Security &amp; Best Practices (Weight: 20%)</label>
                            <span id="scoreVal_sec" style="font-weight:800; color:#0284c7; font-size:0.95rem;">${crit.security.score} / 5</span>
                        </div>
                        <input type="range" min="1" max="5" value="${crit.security.score}" id="slider_sec" style="width:100%;" oninput="updateRubricTotal()">
                        <div style="font-size:0.75rem; color:#64748b; margin-top:2px;">${crit.security.comment}</div>
                    </div>

                    <!-- Criterion 5 -->
                    <div style="background:white; border:1px solid #e2e8f0; border-radius:6px; padding:0.75rem 1rem;">
                        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.25rem;">
                            <label style="font-weight:700; font-size:0.82rem; color:#0f172a;">5. Documentation &amp; Viva Readiness (Weight: 20%)</label>
                            <span id="scoreVal_doc" style="font-weight:800; color:#0284c7; font-size:0.95rem;">${crit.documentation.score} / 5</span>
                        </div>
                        <input type="range" min="1" max="5" value="${crit.documentation.score}" id="slider_doc" style="width:100%;" oninput="updateRubricTotal()">
                        <div style="font-size:0.75rem; color:#64748b; margin-top:2px;">${crit.documentation.comment}</div>
                    </div>
                </div>
            </div>

            <!-- Constructive Academic Feedback -->
            <div style="margin-bottom:1.25rem;">
                <label style="font-weight:700; color:#0f172a; font-size:0.82rem; display:block; margin-bottom:0.3rem;">
                    📝 Faculty Constructive Academic Feedback (Editable):
                </label>
                <textarea id="rubricFeedbackText" class="form-control" rows="3" style="width:100%; font-size:0.83rem;">${d.draft_feedback}</textarea>
            </div>

            <!-- Decision & Official Competency Statement -->
            <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:1rem; display:flex; flex-direction:column; gap:0.75rem;">
                <div>
                    <label style="font-weight:700; color:#0f172a; font-size:0.82rem; display:block; margin-bottom:0.3rem;">
                        Academic Decision:
                    </label>
                    <div style="display:flex; gap:1.5rem;">
                        <label style="display:flex; align-items:center; gap:0.4rem; cursor:pointer;">
                            <input type="radio" name="facultyDecisionRadio" value="competent" ${d.recommended_decision === 'competent' ? 'checked' : ''}>
                            <span style="font-weight:600; color:#16a34a;">✅ Sign-Off Competent</span>
                        </label>
                        <label style="display:flex; align-items:center; gap:0.4rem; cursor:pointer;">
                            <input type="radio" name="facultyDecisionRadio" value="needs_improvement" ${d.recommended_decision !== 'competent' ? 'checked' : ''}>
                            <span style="font-weight:600; color:#dc2626;">⚠️ Needs Improvement (14-Day Resubmission Window)</span>
                        </label>
                    </div>
                </div>

                <div>
                    <label style="font-weight:700; color:#0f172a; font-size:0.82rem; display:block; margin-bottom:0.3rem;">
                        Official Competency Statement for Institutional Academic Record:
                    </label>
                    <input type="text" id="rubricStatementInput" class="form-control" value="${d.suggested_competency_statement}" style="width:100%; font-size:0.82rem;">
                </div>
            </div>
        `;
    })
    .catch(err => {
        body.innerHTML = `
            <div style="padding:1.5rem; color:#dc2626;">
                <strong>Error generating rubric draft:</strong> ${err.message}.
                <div style="margin-top:0.75rem;">
                    <button class="btn btn-outline btn-sm" onclick="closeModal('aiRubricModal')">Close</button>
                </div>
            </div>
        `;
    });
}

function updateRubricTotal() {
    const s1 = parseInt(document.getElementById("slider_func")?.value || 4);
    const s2 = parseInt(document.getElementById("slider_qual")?.value || 4);
    const s3 = parseInt(document.getElementById("slider_ai")?.value || 4);
    const s4 = parseInt(document.getElementById("slider_sec")?.value || 4);
    const s5 = parseInt(document.getElementById("slider_doc")?.value || 4);

    if (document.getElementById("scoreVal_func")) document.getElementById("scoreVal_func").textContent = `${s1} / 5`;
    if (document.getElementById("scoreVal_qual")) document.getElementById("scoreVal_qual").textContent = `${s2} / 5`;
    if (document.getElementById("scoreVal_ai")) document.getElementById("scoreVal_ai").textContent = `${s3} / 5`;
    if (document.getElementById("scoreVal_sec")) document.getElementById("scoreVal_sec").textContent = `${s4} / 5`;
    if (document.getElementById("scoreVal_doc")) document.getElementById("scoreVal_doc").textContent = `${s5} / 5`;

    const total25 = s1 + s2 + s3 + s4 + s5;
    const total100 = Math.round((total25 / 25.0) * 100);

    const disp = document.getElementById("rubricScoreDisplay");
    if (disp) disp.textContent = total25;

    let grade = "F";
    if (total100 >= 90) grade = "O";
    else if (total100 >= 80) grade = "A+";
    else if (total100 >= 70) grade = "A";
    else if (total100 >= 60) grade = "B+";
    else if (total100 >= 50) grade = "C";

    const badge = document.getElementById("rubricGradeBadge");
    if (badge) {
        badge.textContent = `Grade ${grade}`;
        badge.className = total100 >= 60 ? "badge badge-success" : "badge badge-danger";
    }
}

function submitFacultyDecisionFromRubric() {
    if (!currentRubricDraft) return;
    const statement = document.getElementById("rubricStatementInput")?.value.trim();
    const feedback = document.getElementById("rubricFeedbackText")?.value.trim();
    const decisionRadio = document.querySelector('input[name="facultyDecisionRadio"]:checked');
    const decision = decisionRadio ? decisionRadio.value : "competent";

    if (!statement) {
        alert("Please enter a competency statement.");
        return;
    }

    const s1 = parseInt(document.getElementById("slider_func")?.value || 4);
    const s2 = parseInt(document.getElementById("slider_qual")?.value || 4);
    const s3 = parseInt(document.getElementById("slider_ai")?.value || 4);
    const s4 = parseInt(document.getElementById("slider_sec")?.value || 4);
    const s5 = parseInt(document.getElementById("slider_doc")?.value || 4);
    const total25 = s1 + s2 + s3 + s4 + s5;

    const snapshot = JSON.stringify({
        evaluated_by: currentUserId,
        rubric_scores: { functionality: s1, code_quality: s2, ai_tool_usage: s3, security: s4, documentation: s5 },
        total_25: total25,
        total_100: Math.round((total25 / 25.0) * 100),
        feedback: feedback
    });

    fetch(`/api/v1/competency-decisions?project_id=${currentRubricDraft.project_id}`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({
            decision: decision,
            competency_statement: statement,
            rubric_version: 1,
            evidence_snapshot: snapshot
        })
    })
    .then(r => r.json())
    .then(res => {
        closeModal("aiRubricModal");
        alert(`✅ Decision successfully recorded: ${decision.toUpperCase()}\n\nOfficial record created and synchronized with JDCOEM Autonomous Academic Office.`);
        loadFacultyReviewQueue();
    })
    .catch(err => alert("Failed to record decision: " + err));
}

function showPassportModal() {
    const modal = document.getElementById("passportModal");
    const body = document.getElementById("passportModalBody");

    const name = currentUserProfile ? currentUserProfile.display_name : "Arun Kumar";
    const roll = "JDCOEM/2026/AI-042";
    const dateStr = new Date().toLocaleDateString('en-IN', { year: 'numeric', month: 'long', day: 'numeric' });

    if (body) {
        body.innerHTML = `
            <div style="text-align:center; margin-bottom:1.25rem; border-bottom:2px solid #e2e8f0; padding-bottom:1rem;">
                <div style="font-size:0.78rem; text-transform:uppercase; letter-spacing:1px; color:#64748b; font-weight:700;">Government of Maharashtra Autonomous Institute</div>
                <h2 style="font-size:1.3rem; color:#0f172a; margin:0.3rem 0;">JD COLLEGE OF ENGINEERING AND MANAGEMENT</h2>
                <div style="font-size:0.85rem; color:#0284c7; font-weight:600;">Technology Integrated Learning (TIL) &middot; AI Innovation Hub</div>
                <div style="font-size:0.75rem; color:#64748b; margin-top:2px;">Certificate ID: JDCOEM-AI-PASS-2026-9814 &middot; Verification Protocol ISO/IEC 42001</div>
            </div>

            <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:1rem; margin-bottom:1.25rem; display:grid; grid-template-columns:1fr 1fr; gap:0.75rem; font-size:0.85rem;">
                <div><strong>Candidate Name:</strong> ${name}</div>
                <div><strong>Enrollment / Roll No:</strong> ${roll}</div>
                <div><strong>Primary Specialization Track:</strong> AI-assisted Software Development</div>
                <div><strong>Current Stage:</strong> <span style="color:#16a34a; font-weight:700;">Level 600 (Job-Ready Portfolio)</span></div>
                <div><strong>Attained Competency Score:</strong> <span style="font-size:1rem; font-weight:800; color:#0284c7;">94 / 100</span></div>
                <div><strong>Issue & Audit Date:</strong> ${dateStr}</div>
            </div>

            <h4 style="font-size:0.9rem; text-transform:uppercase; color:#334155; margin-bottom:0.5rem;">Verified Course Outcome (CO) Mastery:</h4>
            <ul style="font-size:0.82rem; color:#475569; padding-left:1.2rem; margin-bottom:1rem; line-height:1.6;">
                <li><strong>CO-1:</strong> Applied fluency with frontier AI coding agents (Copilot, Cursor, Claude Code) with documented context history.</li>
                <li><strong>CO-2:</strong> Full-stack system architecture, API schema engineering, and automated unit testing (&gt;85% branch coverage).</li>
                <li><strong>CO-3:</strong> Security hardening, OWASP Top 10 SAST scanning, and zero credential leakage compliance.</li>
                <li><strong>CO-4:</strong> Continuous integration and production container deployment via GitHub Actions & Docker.</li>
            </ul>

            <h4 style="font-size:0.9rem; text-transform:uppercase; color:#334155; margin-bottom:0.5rem;">Verified Capstone Industry Project:</h4>
            <div style="background:#f0f9ff; border:1px solid #bae6fd; border-radius:6px; padding:0.75rem; font-size:0.82rem; margin-bottom:1.25rem;">
                <strong>Title:</strong> Decoupled Campus Event Booking & QR Pass Service (Level 2)<br>
                <strong>Deliverable URL:</strong> <a href="https://github.com/arun-kumar-jdcoem" target="_blank">https://github.com/arun-kumar-jdcoem</a><br>
                <strong>Evaluator:</strong> Dr. Suresh Sharma (Faculty Assessor) &middot; Status: <span style="color:#16a34a; font-weight:700;">Competent &amp; Signed-Off</span>
            </div>

            <div style="display:flex; justify-content:space-between; align-items:flex-end; border-top:1px dashed #cbd5e1; padding-top:1rem; font-size:0.78rem; color:#64748b;">
                <div>
                    <strong>Digital Verification Hash:</strong><br>
                    <code>SHA256: 7d4a89bc21e90b8f...jdcoem.ac.in/verify</code>
                </div>
                <div style="text-align:right;">
                    <strong>Rohit Sharma</strong><br>
                    TIL Admin &amp; Hub Coordinator<br>
                    JD College of Engineering and Management
                </div>
            </div>
        `;
    }

    showModal("passportModal");
}

function printPassport() {
    window.print();
}

// ═════════════════════════════════════════════════════════════════════════════
// 12. FACULTY PROJECT STUDIO CONTROLLER
// ═════════════════════════════════════════════════════════════════════════════

function openFacultyProjectModal() {
    showModal("facultyProjectModal");
}

function saveFacultyProjectKit() {
    const title = document.getElementById("facProjTitle").value.trim();
    const code = document.getElementById("facProjCode").value.trim();
    const trackId = document.getElementById("facProjTrack").value;
    const domain = document.getElementById("facProjDomain").value;
    const difficulty = parseInt(document.getElementById("facProjDifficulty").value, 10);
    const desc = document.getElementById("facProjDesc").value.trim();
    const tools = document.getElementById("facProjTools").value.trim();
    const beneficiary = document.getElementById("facProjBeneficiary").value.trim();
    const successMetric = document.getElementById("facProjSuccessMetric").value.trim();
    const deliverables = document.getElementById("facProjDeliverables").value.trim();

    if (!title || !code || !desc) {
        alert("Please fill in the project title, project code, and description.");
        return;
    }

    const payload = {
        code: code,
        title: title,
        track_id: trackId,
        difficulty_level: difficulty,
        domain: domain,
        beneficiary: beneficiary || "Campus & Industry Partners",
        success_metric: successMetric || "Functional production demonstration",
        rubric_spec: {
            mandatory_ai_tools: tools.split(",").map(t => t.trim()).filter(Boolean),
            deliverables_spec: deliverables,
            overview: desc
        }
    };

    fetch("/api/v1/projects", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify(payload)
    })
    .then(async r => {
        const res = await r.json();
        if (!r.ok) {
            alert(`Error creating project: ${res.detail || "Validation failed"}`);
            return;
        }
        alert("Project kit successfully published to JDCOEM Project Bank!");
        closeModal("facultyProjectModal");
        loadProjects();
    })
    .catch(err => alert("Error: " + err));
}

// ═════════════════════════════════════════════════════════════════════════════
// 13. HOD ANALYTICS CONTROLLER
// ═════════════════════════════════════════════════════════════════════════════

function loadHodAnalytics() {
    const branch = document.getElementById("hodDeptFilter")?.value || "AIDS";
    const sem = document.getElementById("hodSemFilter")?.value || "";
    let url = `/api/v1/hod/analytics?branch=${encodeURIComponent(branch)}`;
    if (sem) url += `&semester=${encodeURIComponent(sem)}`;

    fetch(url, {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        const d = res.data;
        if (!d) return;

        // Render KPIs
        const kpiGrid = document.getElementById("hodKpiGrid");
        if (kpiGrid) {
            kpiGrid.innerHTML = `
                <div class="card" style="background:#eff6ff; border-color:#bfdbfe;">
                    <div style="font-size:0.75rem; text-transform:uppercase; color:#1e40af; font-weight:700;">Total Enrolled Students</div>
                    <div style="font-size:1.8rem; font-weight:800; color:#1e3a8a; margin:0.3rem 0;">${d.kpis.total_enrolled_students}</div>
                    <div style="font-size:0.75rem; color:#3b82f6;">Branch: ${d.department.code}</div>
                </div>
                <div class="card" style="background:#f0fdf4; border-color:#bbf7d0;">
                    <div style="font-size:0.75rem; text-transform:uppercase; color:#166534; font-weight:700;">Active Projects</div>
                    <div style="font-size:1.8rem; font-weight:800; color:#14532d; margin:0.3rem 0;">${d.kpis.total_active_projects}</div>
                    <div style="font-size:0.75rem; color:#16a34a;">Industry kits in execution</div>
                </div>
                <div class="card" style="background:#fefce8; border-color:#fef08a;">
                    <div style="font-size:0.75rem; text-transform:uppercase; color:#854d0e; font-weight:700;">Milestone Completion</div>
                    <div style="font-size:1.8rem; font-weight:800; color:#713f12; margin:0.3rem 0;">${d.kpis.milestone_completion_rate}</div>
                    <div style="font-size:0.75rem; color:#ca8a04;">Passing rubric target &ge; 70%</div>
                </div>
                <div class="card" style="background:#faf5ff; border-color:#e9d5ff;">
                    <div style="font-size:0.75rem; text-transform:uppercase; color:#6b21a8; font-weight:700;">NBA / NAAC Compliance</div>
                    <div style="font-size:1.8rem; font-weight:800; color:#581c87; margin:0.3rem 0;">100%</div>
                    <div style="font-size:0.75rem; color:#9333ea;">Tier-II Criteria Attained</div>
                </div>
            `;
        }

        // Render Top AI Tools
        const toolsContainer = document.getElementById("hodAiToolsList");
        if (toolsContainer) {
            toolsContainer.innerHTML = (d.top_ai_tools || []).map(t => `
                <div style="margin-bottom:0.75rem;">
                    <div style="display:flex; justify-content:space-between; font-size:0.82rem; margin-bottom:0.25rem;">
                        <strong>${t.name} <span style="font-size:0.72rem; color:var(--text-muted); font-weight:normal;">(${t.category})</span></strong>
                        <span style="color:#0284c7; font-weight:700;">${t.proficiency} (${t.students_count} students)</span>
                    </div>
                    <div style="height:8px; background:#e2e8f0; border-radius:4px; overflow:hidden;">
                        <div style="width:${t.proficiency}; height:100%; background:linear-gradient(90deg, #38bdf8, #2563eb);"></div>
                    </div>
                </div>
            `).join("");
        }

        // Render NBA PO Attainment
        const nbaContainer = document.getElementById("hodNbaList");
        if (nbaContainer) {
            nbaContainer.innerHTML = (d.nba_program_outcomes || []).map(p => `
                <div style="display:flex; justify-content:space-between; align-items:center; padding:0.5rem 0; border-bottom:1px solid #f1f5f9; font-size:0.8rem;">
                    <div>
                        <strong>${p.po_code}:</strong> <span>${p.title}</span>
                    </div>
                    <div style="text-align:right;">
                        <span class="badge ${p.status === 'Attained' ? 'badge-success' : 'badge-warning'}" style="font-size:0.72rem;">${p.status}</span>
                        <div style="font-size:0.7rem; color:var(--text-muted); margin-top:2px;">${p.attainment_level}</div>
                    </div>
                </div>
            `).join("");
        }

        // Render Student Roster
        const rosterBody = document.getElementById("hodStudentRosterBody");
        if (rosterBody) {
            if (!d.student_roster || d.student_roster.length === 0) {
                rosterBody.innerHTML = `<tr><td colspan="7" style="text-align:center; padding:1rem; color:var(--text-muted);">No students found for current filter.</td></tr>`;
            } else {
                rosterBody.innerHTML = d.student_roster.map(s => `
                    <tr style="border-bottom:1px solid #e2e8f0;">
                        <td style="padding:8px 12px; font-weight:600; font-family:monospace;">${s.roll_no}</td>
                        <td style="padding:8px 12px; font-weight:600;">${s.name}</td>
                        <td style="padding:8px 12px;">${s.semester} / ${s.branch}</td>
                        <td style="padding:8px 12px; font-size:0.8rem; color:#2563eb;">${s.active_project}</td>
                        <td style="padding:8px 12px;">
                            <span class="badge badge-info" style="font-size:0.7rem;">${s.milestone_progress}</span>
                        </td>
                        <td style="padding:8px 12px; font-weight:700; color:#16a34a;">${s.competency_score}%</td>
                        <td style="padding:8px 12px;">
                            <button class="btn btn-outline btn-sm" style="font-size:0.75rem; padding:3px 8px;" onclick="openPublicPortfolio('${s.id}')">
                                🎓 View Portfolio
                            </button>
                        </td>
                    </tr>
                `).join("");
            }
        }
    })
    .catch(err => console.error("Error loading HOD analytics:", err));
}

// ═════════════════════════════════════════════════════════════════════════════
// 14. COORDINATOR STUDENT ONBOARDING CONTROLLER
// ═════════════════════════════════════════════════════════════════════════════

function loadCoordinatorOnboarding() {
    loadCoordinatorStudents();
}

function loadCoordinatorStudents() {
    fetch("/api/v1/coordinator/students", {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        const list = res.data || [];
        const body = document.getElementById("coordinatorStudentRosterBody");
        if (!body) return;
        if (list.length === 0) {
            body.innerHTML = `<tr><td colspan="7" style="text-align:center; padding:1.5rem; color:var(--text-muted);">No provisioned students found.</td></tr>`;
            return;
        }
        body.innerHTML = list.map(s => `
            <tr style="border-bottom:1px solid #e2e8f0;">
                <td style="padding:8px 12px; font-family:monospace; font-weight:600;">${s.roll_no}</td>
                <td style="padding:8px 12px; font-weight:600;">${s.name}</td>
                <td style="padding:8px 12px; color:#2563eb;">${s.email}</td>
                <td style="padding:8px 12px; font-size:0.8rem;">${s.department}</td>
                <td style="padding:8px 12px;"><span class="badge badge-info" style="font-size:0.7rem;">${s.branch}</span></td>
                <td style="padding:8px 12px;">
                    <span class="badge badge-success" style="font-size:0.7rem;">✓ Enabled (@jdcoem.ac.in)</span>
                </td>
                <td style="padding:8px 12px;">
                    <button class="btn btn-outline btn-sm" style="font-size:0.75rem; padding:2px 8px;" onclick="openPublicPortfolio('${s.id}')">
                        Portfolio
                    </button>
                </td>
            </tr>
        `).join("");
    })
    .catch(err => console.error("Error loading coordinator students:", err));
}

function loadSampleCsv() {
    const sample = `semester,branch,roll_no,name,email
Semester 3,AIDS,STU2026101,Neha Deshmukh,neha.deshmukh@jdcoem.ac.in
Semester 3,AIDS,STU2026102,Kunal Patil,kunal.patil@jdcoem.ac.in
Semester 3,CSE,STU2026103,Tanvi Kulkarni,tanvi.kulkarni@jdcoem.ac.in
Semester 3,CSE,STU2026104,Amitabh Sen,amitabh.sen@jdcoem.ac.in
Semester 5,IT,STU2026105,Sneha Rao,sneha.rao@jdcoem.ac.in`;
    document.getElementById("onboardCsvInput").value = sample;
}

function submitBulkStudents() {
    const raw = document.getElementById("onboardCsvInput").value.trim();
    const branch = document.getElementById("onboardBranch").value;
    const semester = document.getElementById("onboardSemester").value;
    const notice = document.getElementById("onboardResultNotice");

    if (!raw) {
        alert("Please paste CSV data or click 'Paste Sample Data' first.");
        return;
    }

    notice.textContent = "Processing upload...";
    fetch("/api/v1/coordinator/students/bulk-upload", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({
            csv_data: raw,
            branch_default: branch,
            semester_default: semester
        })
    })
    .then(async r => {
        const res = await r.json();
        if (!r.ok) {
            alert(`Error uploading students: ${res.detail || "Validation error"}`);
            notice.textContent = "";
            return;
        }
        notice.textContent = `✓ ${res.message}`;
        alert(`Success: ${res.data.created_count} students provisioned, ${res.data.skipped_count} skipped.`);
        loadCoordinatorStudents();
    })
    .catch(err => {
        alert("Error: " + err);
        notice.textContent = "";
    });
}

function simulateGoogleLogin() {
    const email = document.getElementById("ssoSimEmail").value.trim();
    const resultDiv = document.getElementById("ssoSimResult");
    if (!email) {
        alert("Enter a student email address.");
        return;
    }

    resultDiv.innerHTML = "Authenticating with Google Workspace...";
    fetch("/api/v1/coordinator/google-sso-login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: email })
    })
    .then(async r => {
        const res = await r.json();
        if (!r.ok) {
            resultDiv.innerHTML = `<span style="color:#dc2626;">❌ ${res.detail || "Authentication Failed"}</span>`;
            return;
        }
        resultDiv.innerHTML = `
            <div style="background:#f0fdf4; border:1px solid #86efac; border-radius:4px; padding:0.5rem; color:#15803d;">
                <strong>✓ Google SSO Success!</strong><br>
                Authenticated as: <strong>${res.data.name}</strong> (${res.data.email})<br>
                Roll: ${res.data.roll_no} &middot; Roles: [${res.data.roles.join(", ")}]<br>
                <button class="btn btn-primary btn-sm" style="margin-top:0.4rem;" onclick="currentUserId='${res.data.user_id}'; loadProfileAndNavigate(); switchView('view-student-workspace');">
                    Switch to this Student Session
                </button>
            </div>
        `;
    })
    .catch(err => {
        resultDiv.innerHTML = `<span style="color:#dc2626;">Error: ${err}</span>`;
    });
}

// ═════════════════════════════════════════════════════════════════════════════
// 15. AUTOMATED COMPETENCY QUIZ CONTROLLER (Rigor-Hardened)
// ═════════════════════════════════════════════════════════════════════════════

let currentQuizModuleId = null;
let currentQuizData = null;
let currentQuizAttemptToken = null;
let quizCountdownInterval = null;

function stopQuizTimer() {
    if (quizCountdownInterval) {
        clearInterval(quizCountdownInterval);
        quizCountdownInterval = null;
    }
    const timerBadge = document.getElementById("quizTimerBadge");
    if (timerBadge) timerBadge.style.display = "none";
}

function startQuizTimer(minutes) {
    stopQuizTimer();
    const timerBadge = document.getElementById("quizTimerBadge");
    if (!timerBadge) return;
    let remaining = (minutes || 15) * 60;
    timerBadge.style.display = "inline-block";
    const tick = () => {
        const m = String(Math.floor(remaining / 60)).padStart(2, "0");
        const s = String(remaining % 60).padStart(2, "0");
        timerBadge.textContent = `⏱️ ${m}:${s}`;
        if (remaining <= 60) {
            timerBadge.style.background = "rgba(220,38,38,0.85)";
        } else {
            timerBadge.style.background = "rgba(255,255,255,0.18)";
        }
        if (remaining <= 0) {
            stopQuizTimer();
            timerBadge.textContent = "⏱️ Time Expired";
            timerBadge.style.display = "inline-block";
            return;
        }
        remaining -= 1;
    };
    tick();
    quizCountdownInterval = setInterval(tick, 1000);
}

function updateQuizAnsweredCounter() {
    if (!currentQuizData || !currentQuizData.questions) return;
    const total = currentQuizData.questions.length;
    let answered = 0;
    currentQuizData.questions.forEach(q => {
        if (document.querySelector(`input[name="quiz_q_${q.id}"]:checked`)) {
            answered++;
        }
    });
    const badge = document.getElementById("quizAnsweredBadge");
    if (badge) {
        badge.textContent = `${answered} of ${total} Answered`;
        if (answered === total) {
            badge.style.background = "rgba(16, 185, 129, 0.4)";
            badge.style.borderColor = "#6ee7b7";
            badge.style.color = "#ecfdf5";
        } else {
            badge.style.background = "rgba(255,255,255,0.22)";
            badge.style.borderColor = "rgba(255,255,255,0.4)";
            badge.style.color = "white";
        }
    }
}

function onQuizOptionSelect(radioInput, qId) {
    if (!radioInput) return;
    radioInput.checked = true;
    const card = document.getElementById(`quiz_card_${qId}`);
    if (card) {
        card.style.borderColor = "#e2e8f0";
        const labels = card.querySelectorAll("label.quiz-option-card");
        labels.forEach(lbl => {
            lbl.style.background = "#f8fafc";
            lbl.style.borderColor = "#e2e8f0";
            lbl.style.boxShadow = "none";
        });
        const parentLabel = radioInput.closest("label.quiz-option-card");
        if (parentLabel) {
            parentLabel.style.background = "#eef2ff";
            parentLabel.style.borderColor = "#818cf8";
            parentLabel.style.boxShadow = "0 1px 3px rgba(99, 102, 241, 0.15)";
        }
    }
    const warningEl = document.getElementById("quizUnansweredWarning");
    if (warningEl && warningEl.style.display !== "none") {
        let remaining = 0;
        currentQuizData.questions.forEach(q => {
            if (!document.querySelector(`input[name="quiz_q_${q.id}"]:checked`)) remaining++;
        });
        if (remaining === 0) {
            warningEl.style.display = "none";
        }
    }
    updateQuizAnsweredCounter();
}

function closeCompetencyQuizModal() {
    stopQuizTimer();
    closeModal("competencyQuizModal");
}

function openCompetencyQuiz(moduleId, moduleCode, moduleTitle) {
    currentQuizModuleId = moduleId;
    currentQuizData = null;
    currentQuizAttemptToken = null;
    stopQuizTimer();

    document.getElementById("quizModalTitle").textContent = `🎯 Comprehensive Competency Exam: ${moduleCode}`;
    document.getElementById("quizModalSubtitle").textContent = `${moduleTitle || "Applied Module"} — Threshold: 80%`;
    const container = document.getElementById("quizQuestionsContainer");
    const resultNotice = document.getElementById("quizResultNotice");
    resultNotice.style.display = "none";
    resultNotice.innerHTML = "";
    const warningEl = document.getElementById("quizUnansweredWarning");
    if (warningEl) {
        warningEl.style.display = "none";
        warningEl.innerHTML = "";
    }
    const badge = document.getElementById("quizAnsweredBadge");
    if (badge) {
        badge.textContent = "0 of 12 Answered";
        badge.style.background = "rgba(255,255,255,0.22)";
        badge.style.borderColor = "rgba(255,255,255,0.4)";
        badge.style.color = "white";
    }
    document.getElementById("quizSubmitBtn").style.display = "none";
    container.innerHTML = "Loading randomized scenario assessment...";
    showModal("competencyQuizModal");

    fetch(`/api/v1/assessments/modules/${moduleId}/quiz`, {
        headers: { "X-User-Id": currentUserId }
    })
    .then(async r => {
        const res = await r.json();
        if (!r.ok) {
            const det = res.detail || {};
            const code = typeof det === "object" ? det.code : "";
            const msg = typeof det === "string" ? det : (det.message || "Assessment locked");

            if (code === "EVIDENCE_REQUIRED") {
                container.innerHTML = `
                    <div style="background:#fffbeb; border:2px solid #fcd34d; border-radius:10px; padding:1.25rem; text-align:center;">
                        <div style="font-size:2rem; margin-bottom:0.4rem;">🧪🔒</div>
                        <h4 style="margin:0 0 0.4rem 0; color:#92400e;">Practical AI Tool Lab Proof Required First</h4>
                        <p style="font-size:0.84rem; color:#78350f; margin-bottom:1rem;">${escHtml(msg)}</p>
                        ${det.faculty_feedback ? `<div style="background:#fef2f2; border:1px solid #fecaca; border-radius:6px; padding:0.5rem; margin-bottom:0.9rem; font-size:0.8rem; color:#991b1b;"><strong>Faculty Revision Feedback:</strong> ${escHtml(det.faculty_feedback)}</div>` : ""}
                        <button class="btn btn-primary btn-sm" onclick="closeCompetencyQuizModal(); openModuleEvidenceModal('${moduleId}')">
                            🧪 Submit AI Tool Proof-of-Work Now
                        </button>
                    </div>
                `;
                return;
            }
            if (code === "COOLDOWN_ACTIVE") {
                const remStr = formatCooldownDuration(det.cooldown_remaining_seconds || 900);
                container.innerHTML = `
                    <div style="background:#fef2f2; border:2px solid #fca5a5; border-radius:10px; padding:1.25rem; text-align:center;">
                        <div style="font-size:2rem; margin-bottom:0.4rem;">⏳</div>
                        <h4 style="margin:0 0 0.4rem 0; color:#991b1b;">Retake Cooldown Active (~${remStr} remaining)</h4>
                        <p style="font-size:0.84rem; color:#7f1d1d; margin-bottom:0.75rem;">${escHtml(msg)}</p>
                        <p style="font-size:0.78rem; color:#64748b;">
                            Previous attempts: <strong>${det.attempt_count || 1}</strong>.
                            ${det.flagged_for_mentor ? "Your faculty mentor can also unlock your attempt after a quick 1-on-1 lab review." : "Use this review window to revisit the 4-Phase Roadmap & hallucination traps."}
                        </p>
                    </div>
                `;
                return;
            }
            container.innerHTML = `<div style="background:#fef2f2; border:1px solid #fecaca; border-radius:8px; padding:1rem; color:#b91c1c;"><strong>🔒 Assessment Locked:</strong> ${escHtml(msg)}</div>`;
            return;
        }

        currentQuizData = res.data;
        currentQuizAttemptToken = res.data?.attempt_token || null;
        if (!currentQuizData || !currentQuizData.questions || currentQuizData.questions.length === 0) {
            container.innerHTML = `<p style="color:var(--text-muted);">No quiz questions configured for this module.</p>`;
            return;
        }

        const totalQ = currentQuizData.questions.length;
        const passPct = currentQuizData.passing_score_percent || 80;
        const timeLimit = currentQuizData.time_limit_minutes || 25;
        document.getElementById("quizModalSubtitle").textContent = `${moduleTitle || "Applied Module"} — ${totalQ} Questions · Pass Mark: ${passPct}%`;
        const footerHint = document.getElementById("quizFooterHint");
        if (footerHint) footerHint.textContent = `Pass Mark: ${passPct}% (${Math.ceil(passPct * totalQ / 100)}/${totalQ}) · Stratified Tool, Debugging & Case-Study Evaluation`;
        if (badge) badge.textContent = `0 of ${totalQ} Answered`;
        document.getElementById("quizSubmitBtn").style.display = "inline-block";
        startQuizTimer(timeLimit);

        const qtLabels = {
            tool_application: "🛠️ Tool Application",
            debugging_scenario: "🐞 Debugging",
            case_study_architecture: "🏭 Case Study",
            concept_mastery: "📘 Concept"
        };

        const glossaryEntries = Object.entries(currentQuizData.bilingual_glossary || {});
        const glossaryHtml = glossaryEntries.length > 0 ? `
            <details style="margin-bottom:0.85rem; background:#f8fafc; border:1px solid var(--border-color); border-radius:8px; padding:0.55rem 0.8rem; font-size:0.78rem;">
                <summary style="cursor:pointer; font-weight:600; color:var(--primary-color);">Bilingual Exam Glossary (EN / Hinglish / Marathi)</summary>
                <div style="margin-top:0.45rem; display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:0.4rem;">
                    ${glossaryEntries.map(([term, tr]) => `<div class="clean-subcard" style="padding:0.4rem 0.55rem;"><strong>${escHtml(term)}</strong><div style="color:var(--text-muted);">HI: ${escHtml(tr.hi)}</div><div style="color:var(--text-muted);">MR: ${escHtml(tr.mr)}</div></div>`).join("")}
                </div>
            </details>
        ` : "";

        container.innerHTML = `
            <div style="background:#eff6ff; border:1px solid #bfdbfe; border-radius:8px; padding:0.7rem 0.9rem; margin-bottom:0.85rem; font-size:0.8rem; color:#1e3a8a;">
                <strong>Comprehensive Exam Mode (${escHtml(currentQuizData.assessment_profile || 'code_exam')}):</strong> <strong>${totalQ}</strong> stratified questions (options shuffled). You need <strong>&ge; ${passPct}%</strong> to pass.
            </div>
            ${glossaryHtml}
            ${currentQuizData.questions.map((q, idx) => `
                <div id="quiz_card_${q.id}" style="margin-bottom:1.1rem; background:white; border:1.5px solid #e2e8f0; border-radius:8px; padding:1rem; transition:border-color 0.2s ease;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.45rem; flex-wrap:wrap; gap:0.4rem;">
                        <div style="display:flex; gap:0.4rem; flex-wrap:wrap;">
                            <span class="badge badge-info" style="font-size:0.68rem;">${escHtml(qtLabels[q.question_type] || '📘 Concept')}</span>
                            <span class="badge badge-info" style="font-size:0.68rem; text-transform:capitalize;">${escHtml(q.difficulty || 'applied')}</span>
                            <span style="font-size:0.68rem; background:#f5f3ff; color:#5b21b6; border:1px solid #ddd6fe; border-radius:4px; padding:1px 6px; font-weight:600;">🤖 ${escHtml(q.tool_focus || 'Applied Lab')}</span>
                        </div>
                        <span style="font-size:0.72rem; color:#64748b; font-weight:600;">Question ${idx + 1} of ${totalQ}</span>
                    </div>
                    <div style="font-weight:700; font-size:0.88rem; color:#0f172a; margin-bottom:0.7rem; line-height:1.45;">
                        ${idx + 1}. ${escHtml(q.question)}
                    </div>
                    <div style="display:flex; flex-direction:column; gap:0.45rem;">
                        ${q.options.map((opt, optIdx) => {
                            const letters = ["A", "B", "C", "D", "E", "F"];
                            const letter = letters[optIdx] || "•";
    return `
                            <label class="quiz-option-card" onclick="onQuizOptionSelect(this.querySelector('input'), '${q.id}')" style="display:flex; align-items:flex-start; gap:0.65rem; font-size:0.83rem; cursor:pointer; color:#334155; padding:8px 12px; border-radius:8px; border:1.5px solid #e2e8f0; background:#f8fafc; transition:all 0.15s ease;">
                                <input type="radio" name="quiz_q_${q.id}" value="${escHtml(opt)}" style="margin-top:3px; accent-color:#6366f1;" onchange="onQuizOptionSelect(this, '${q.id}')">
                                <span style="font-weight:700; color:#4f46e5; min-width:18px;">${letter}.</span>
                                <span style="line-height:1.4; flex:1;">${escHtml(opt)}</span>
                            </label>
                            `;
                        }).join("")}
                    </div>
                </div>
            `).join("")}
        `;
    })
    .catch(err => {
        container.innerHTML = `<p style="color:#dc2626;">Error loading quiz: ${escHtml(err.message || err)}</p>`;
    });
}

function submitCompetencyQuiz() {
    if (!currentQuizData || !currentQuizModuleId) return;

    const answers = {};
    const missingIds = [];
    currentQuizData.questions.forEach(q => {
        const card = document.getElementById(`quiz_card_${q.id}`);
        const selected = document.querySelector(`input[name="quiz_q_${q.id}"]:checked`);
        if (selected) {
            answers[q.id] = selected.value;
            if (card) card.style.borderColor = "#e2e8f0";
        } else {
            missingIds.push(q.id);
            if (card) card.style.borderColor = "#dc2626";
        }
    });

    const warningEl = document.getElementById("quizUnansweredWarning");
    if (missingIds.length > 0) {
        if (warningEl) {
            warningEl.style.display = "block";
            const qLabels = missingIds.map(id => {
                const idx = currentQuizData.questions.findIndex(q => q.id === id);
    return `Q${idx + 1}`;
            }).join(", ");
            warningEl.innerHTML = `⚠️ <strong>Please complete all questions before submitting:</strong> ${missingIds.length} unanswered (${qLabels}). Answering all questions ensures your attempt is evaluated accurately and prevents retake cooldowns.`;
        }
        const firstMissing = document.getElementById(`quiz_card_${missingIds[0]}`);
        if (firstMissing) {
            firstMissing.scrollIntoView({ behavior: "smooth", block: "center" });
        }
        return;
    } else if (warningEl) {
        warningEl.style.display = "none";
    }

    stopQuizTimer();

    fetch(`/api/v1/assessments/modules/${currentQuizModuleId}/quiz-submit`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({
            answers: answers,
            attempt_token: currentQuizAttemptToken
        })
    })
    .then(async r => {
        const res = await r.json();
        const resultNotice = document.getElementById("quizResultNotice");
        resultNotice.style.display = "block";

        if (!r.ok) {
            const det = res.detail || {};
            resultNotice.style.background = "#fef2f2";
            resultNotice.style.borderColor = "#fecaca";
            resultNotice.innerHTML = `<strong style="color:#b91c1c;">❌ Submission Rejected:</strong> ${escHtml(typeof det === 'string' ? det : (det.message || 'Unable to submit'))}`;
            return;
        }

        const resData = res.data || res;
        const passed = Boolean(resData.passed);
        const scorePct = resData.score_percent;
        const correctCount = resData.correct_count;
        const totalQ = resData.total_questions || currentQuizData.questions.length;
        const feedback = resData.feedback || [];

        if (passed) {
            resultNotice.style.background = "#f0fdf4";
            resultNotice.style.borderColor = "#86efac";
            resultNotice.innerHTML = `
                <div style="color:#15803d; font-size:0.92rem;">
                    <strong>🎉 Mastery Assessment Passed! Score: ${scorePct}% (${correctCount}/${totalQ})</strong>
                    <div style="margin-top:0.35rem; font-size:0.82rem;">
                        ✓ Milestone Cleared · Recorded in Skill &amp; Tool Passport.
                    </div>
                    ${resData.next_milestone_unlocked ? `
                        <div style="margin-top:0.45rem; background:white; border:1px solid #86efac; border-radius:6px; padding:0.45rem 0.65rem; font-size:0.8rem; color:#166534;">
                            🔓 <strong>Next Milestone Unlocked:</strong> ${escHtml(resData.next_milestone_unlocked.code)}: ${escHtml(resData.next_milestone_unlocked.title)}
                        </div>
                    ` : `
                        <div style="margin-top:0.45rem; background:white; border:1px solid #86efac; border-radius:6px; padding:0.45rem 0.65rem; font-size:0.8rem; color:#166534;">
                            🏆 <strong>Track Completed!</strong> All milestones cleared in this track.
                        </div>
                    `}
                    <details style="margin-top:0.6rem; font-size:0.78rem; color:#1e293b;">
                        <summary style="cursor:pointer; font-weight:700;">Review Rationales (${feedback.length} items)</summary>
                        <div style="margin-top:0.4rem; display:flex; flex-direction:column; gap:0.35rem;">
                            ${feedback.map((f, i) => `
                                <div style="background:white; padding:0.45rem; border-radius:4px; border:1px solid #dcfce7;">
                                    <strong>${f.is_correct ? '✓' : '✗'} Q${i + 1}:</strong> ${escHtml(f.explanation)}
                                </div>
                            `).join("")}
                        </div>
                    </details>
                </div>
            `;
            document.getElementById("quizSubmitBtn").style.display = "none";
            loadTrackJourney();
            loadTracks();
            loadFoundationStatus();
            loadSkillPassport();
        } else {
            const cd = resData.cooldown;
            const cdText = cd ? `Retake available in ~${cd.cooldown_minutes} min.` : "Review missed concepts carefully before retrying.";
            resultNotice.style.background = "#fef2f2";
            resultNotice.style.borderColor = "#fecaca";
            resultNotice.innerHTML = `
                <div style="color:#b91c1c; font-size:0.92rem;">
                    <strong>❌ Score: ${scorePct}% (${correctCount}/${totalQ}) — Threshold is ${resData.passing_score_percent || 83}%</strong>
                    <div style="margin-top:0.3rem; font-size:0.8rem;">
                        ⏳ ${escHtml(cdText)} ${resData.flagged_for_mentor ? "<strong style='display:block; margin-top:3px;'>🚨 3+ attempts reached — schedule a brief check-in with your Faculty Mentor.</strong>" : ""}
                    </div>
                    <div style="margin-top:0.55rem; display:flex; flex-direction:column; gap:0.35rem; font-size:0.78rem; color:#7f1d1d;">
                        ${feedback.filter(f => !f.is_correct).map(f => `
                            <div style="background:white; border:1px solid #fecaca; border-radius:4px; padding:0.45rem;">
                                <strong>💡 Study Hint (${escHtml(f.tool_focus || 'Concept')}):</strong> ${escHtml(f.concept_hint || 'Re-read the module lab phase guide and hallucination traps.')}
                            </div>
                        `).join("")}
                    </div>
                </div>
            `;
            document.getElementById("quizSubmitBtn").style.display = "none";
            loadTrackJourney();
            loadTracks();
        }
    })
    .catch(err => alert("Error submitting quiz: " + (err.message || err)));
}

// ═════════════════════════════════════════════════════════════════════════════
// 16. PUBLIC PORTFOLIO & ATS RESUME BUILDER
// ═════════════════════════════════════════════════════════════════════════════

let currentPublicPortfolioData = null;

function openPublicPortfolio(userId) {
    const uid = userId || currentUserId || "usr-std-01";
    showModal("publicPortfolioModal");
    const container = document.getElementById("publicPortfolioBody");
    container.innerHTML = "Loading verified public portfolio...";

    fetch(`/api/v1/public/portfolio/${uid}`)
    .then(r => r.json())
    .then(res => {
        currentPublicPortfolioData = res.data;
        const p = res.data;
        if (!p) {
            container.innerHTML = "<p>Portfolio not found.</p>";
            return;
        }

        const aiTools = p.ai_tool_passport || p.ai_tools_verified || [];
        const projects = p.verified_projects || p.projects || [];
        const vmeta = p.verification_metadata || p.verification_stamp || {};

        container.innerHTML = `
            <!-- Top Verified Banner -->
            <div style="background:white; border:1px solid #e2e8f0; border-radius:10px; padding:1.5rem; margin-bottom:1.25rem; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:1rem;">
                <div>
                    <div style="display:flex; align-items:center; gap:8px;">
                        <span class="badge badge-success" style="font-size:0.75rem;">Verified Candidate</span>
                        <a href="/portfolio/${uid}" target="_blank" class="btn btn-outline btn-sm" style="font-size:0.72rem; padding:2px 8px; text-decoration:none; color:#0284c7; font-weight:700;">
                            🔗 Open Standalone Public Webpage ↗
                        </a>
                    </div>
                    <h2 style="margin:0.3rem 0; font-size:1.5rem; color:#0f172a;">${p.student_profile.name}</h2>
                    <div style="color:#64748b; font-size:0.85rem;">
                        <strong>${p.student_profile.roll_no}</strong> &middot; ${p.student_profile.department} (${p.student_profile.branch}) &middot; ${p.student_profile.semester}
                    </div>
                    <div style="color:#0369a1; font-size:0.82rem; margin-top:0.25rem;">
                        🏛️ ${p.student_profile.institution} &middot; Academic Year: ${p.student_profile.academic_year || '2026-2027'}
                    </div>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:0.75rem; color:#64748b; text-transform:uppercase; font-weight:700;">Competency Rating</div>
                    <div style="font-size:2rem; font-weight:900; color:#0284c7;">${p.student_profile.competency_score}<span style="font-size:1rem; font-weight:normal; color:#64748b;">/100</span></div>
                    <div style="font-size:0.75rem; color:#16a34a; font-weight:600;">${p.student_profile.status}</div>
                </div>
            </div>

            <!-- Two-Column Grid: AI Tools & Verified Course Outcomes -->
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:1.25rem; margin-bottom:1.25rem;">
                <!-- AI Tools Verified Stack -->
                <div style="background:white; border:1px solid #e2e8f0; border-radius:10px; padding:1.25rem;">
                    <h3 style="font-size:0.95rem; text-transform:uppercase; color:#0f172a; margin-top:0; margin-bottom:0.75rem;">🤖 Verified AI Tools Stack:</h3>
                    <div style="display:flex; flex-direction:column; gap:0.5rem;">
                        ${aiTools.map(t => `
                            <div style="display:flex; justify-content:space-between; align-items:center; background:#f8fafc; border:1px solid #e2e8f0; border-radius:6px; padding:0.5rem 0.75rem;">
                                <div>
                                    <strong style="color:#4338ca; font-size:0.82rem;">${t.tool_name}</strong>
                                    <div style="font-size:0.7rem; color:#64748b;">${t.activity || t.verified_deliverable || ''}</div>
                                </div>
                                <span class="badge badge-success" style="font-size:0.68rem;">${t.verified_at || 'Verified'}</span>
                            </div>
                        `).join("")}
                    </div>
                </div>

                <!-- Verified Course Outcomes (CO-PO) -->
                <div style="background:white; border:1px solid #e2e8f0; border-radius:10px; padding:1.25rem;">
                    <h3 style="font-size:0.95rem; text-transform:uppercase; color:#0f172a; margin-top:0; margin-bottom:0.75rem;">📊 Course Outcome (CO) Attainment:</h3>
                    <div style="display:flex; flex-direction:column; gap:0.5rem;">
                        ${(p.course_outcomes || []).map(co => `
                            <div style="font-size:0.8rem; border-bottom:1px solid #f1f5f9; padding-bottom:0.35rem;">
                                <div style="display:flex; justify-content:space-between; align-items:center;">
                                    <strong>${co.code}: ${co.title}</strong>
                                    <span style="color:#16a34a; font-weight:700; font-size:0.75rem;">${co.attainment || co.score + '%'}</span>
                                </div>
                            </div>
                        `).join("")}
                    </div>
                </div>
            </div>

            <!-- Verified Capstone Industry Projects -->
            <div style="background:white; border:1px solid #e2e8f0; border-radius:10px; padding:1.25rem; margin-bottom:1.25rem;">
                <h3 style="font-size:0.95rem; text-transform:uppercase; color:#0f172a; margin-top:0; margin-bottom:0.75rem;">🚀 Capstone Industry Projects:</h3>
                ${projects.map(proj => `
                    <div style="background:#f8fafc; border:1px solid #cbd5e1; border-radius:8px; padding:1rem; margin-bottom:0.75rem;">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:0.5rem;">
                            <div>
                                <span class="badge badge-info" style="font-size:0.7rem;">${proj.domain} &middot; Level ${proj.difficulty_level}</span>
                                <h4 style="margin:0.25rem 0; font-size:1.05rem; color:#0f172a;">${proj.title}</h4>
                                <p style="font-size:0.82rem; color:#475569; margin:0.25rem 0;">${proj.success_metric || proj.description || ''}</p>
                            </div>
                            <span class="badge badge-success" style="font-size:0.75rem;">${proj.verification_status || proj.status}</span>
                        </div>
                        <div style="display:flex; gap:1.5rem; font-size:0.78rem; color:#64748b; margin-top:0.5rem; flex-wrap:wrap;">
                            <div><strong>Assessor:</strong> ${proj.verified_by || proj.evaluator || 'Faculty'}</div>
                            <div><strong>Deliverable:</strong> <a href="${proj.deliverable_url || proj.repository_url}" target="_blank" style="color:#2563eb;">${proj.deliverable_url || proj.repository_url} ↗</a></div>
                        </div>
                    </div>
                `).join("")}
            </div>

            <!-- Digital Seal & Cryptographic Provenance -->
            <div style="background:#f1f5f9; border:1px dashed #cbd5e1; border-radius:8px; padding:1rem; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.75rem; font-size:0.78rem;">
                <div>
                    <strong>Verification Stamp:</strong><br>
                    <code style="color:#0369a1;">${vmeta.digital_verification_hash || vmeta.certificate_id || 'JDCOEM-PASS-VERIFIED'}</code>
                </div>
                <div style="text-align:right;">
                    <strong>Authority:</strong> ${vmeta.signed_by || 'TIL Admin & Hub Coordinator'}<br>
                    <span style="color:#64748b;">Issued on: ${vmeta.verified_date || 'November 2026'}</span>
                </div>
            </div>
        `;
    })
    .catch(err => {
        container.innerHTML = `<p style="color:#dc2626;">Error loading portfolio: ${err}</p>`;
    });
}

function copyPortfolioLink() {
    const uid = currentUserId || "usr-std-01";
    const url = window.location.origin + `/portfolio/${uid}`;
    navigator.clipboard.writeText(url).then(() => {
        alert("Public portfolio link copied to clipboard:\n" + url);
    }).catch(() => {
        prompt("Copy portfolio link:", url);
    });
}

function openResumeBuilder(userId) {
    const uid = userId || currentUserId;
    showModal("resumeBuilderModal");
    const container = document.getElementById("resumePrintContainer");
    container.innerHTML = "Generating ATS-formatted Harvard Tech Resume...";

    fetch(`/api/v1/public/portfolio/${uid}/resume`)
    .then(r => r.json())
    .then(res => {
        const d = res.data;
        if (!d) return;

        container.innerHTML = `
            <div style="max-width:760px; margin:0 auto; font-family:'Times New Roman', serif; color:#111; line-height:1.35; font-size:10.5pt;">
                <!-- Header -->
                <div style="text-align:center; border-bottom:1.5pt solid #111; padding-bottom:6pt; margin-bottom:10pt;">
                    <div style="font-size:18pt; font-weight:bold; letter-spacing:0.5px; text-transform:uppercase;">${d.header.name}</div>
                    <div style="font-size:10pt; margin-top:3pt;">
                        ${d.header.location} &middot; ${d.header.email} &middot; Roll: ${d.header.roll_no}
                    </div>
                    <div style="font-size:9pt; margin-top:2pt;">
                        <a href="https://${d.header.github}" style="color:#111; text-decoration:none;">${d.header.github}</a> &middot;
                        <a href="https://${d.header.linkedin}" style="color:#111; text-decoration:none;">${d.header.linkedin}</a> &middot;
                        <a href="${d.header.portfolio_url}" style="color:#111; text-decoration:none;">Verified Institutional Portfolio</a>
                    </div>
                </div>

                <!-- Summary -->
                <div style="margin-bottom:10pt;">
                    <div style="font-size:11pt; font-weight:bold; text-transform:uppercase; border-bottom:0.5pt solid #555; padding-bottom:1pt; margin-bottom:3pt;">
                        Professional Summary
                    </div>
                    <div style="text-align:justify; font-size:9.5pt;">${d.summary}</div>
                </div>

                <!-- Education -->
                <div style="margin-bottom:10pt;">
                    <div style="font-size:11pt; font-weight:bold; text-transform:uppercase; border-bottom:0.5pt solid #555; padding-bottom:1pt; margin-bottom:3pt;">
                        Education
                    </div>
                    ${d.education.map(e => `
                        <div style="display:flex; justify-content:space-between; font-weight:bold; font-size:10pt;">
                            <span>${e.institution}</span>
                            <span>${e.graduation_year}</span>
                        </div>
                        <div style="display:flex; justify-content:space-between; font-size:9.5pt; font-style:italic;">
                            <span>${e.degree} &middot; Grade: ${e.grade}</span>
                            <span>${e.location}</span>
                        </div>
                    `).join("")}
                </div>

                <!-- Technical Skills & AI Tool Stack -->
                <div style="margin-bottom:10pt;">
                    <div style="font-size:11pt; font-weight:bold; text-transform:uppercase; border-bottom:0.5pt solid #555; padding-bottom:1pt; margin-bottom:3pt;">
                        Technical Skills &amp; AI Toolchain
                    </div>
                    <div style="font-size:9.5pt; line-height:1.4;">
                        <div><strong>Programming Languages:</strong> ${d.technical_skills.programming_languages.join(", ")}</div>
                        <div><strong>Frameworks &amp; Systems:</strong> ${d.technical_skills.frameworks_and_libraries.join(", ")}</div>
                        <div><strong>Frontier AI Coding Agents:</strong> ${d.technical_skills.frontier_ai_tools.join(", ")}</div>
                        <div><strong>Cloud &amp; DevOps:</strong> ${d.technical_skills.cloud_and_devops.join(", ")}</div>
                    </div>
                </div>

                <!-- Projects -->
                <div style="margin-bottom:10pt;">
                    <div style="font-size:11pt; font-weight:bold; text-transform:uppercase; border-bottom:0.5pt solid #555; padding-bottom:1pt; margin-bottom:3pt;">
                        Industry Projects &amp; Capstones
                    </div>
                    ${d.projects.map(p => `
                        <div style="margin-bottom:6pt;">
                            <div style="display:flex; justify-content:space-between; font-weight:bold; font-size:10pt;">
                                <span>${p.title} | <span style="font-weight:normal; font-style:italic; font-size:9pt;">${p.role}</span></span>
                                <span style="font-size:9pt; font-weight:normal;">${p.date_range}</span>
                            </div>
                            <div style="font-size:8.5pt; color:#444; margin-bottom:2pt;">
                                <strong>Stack &amp; Tools:</strong> ${p.tools_used.join(", ")}
                            </div>
                            <ul style="margin:2pt 0; padding-left:14pt; font-size:9pt;">
                                ${p.highlights.map(h => `<li>${h}</li>`).join("")}
                            </ul>
                        </div>
                    `).join("")}
                </div>

                <!-- Certifications -->
                <div>
                    <div style="font-size:11pt; font-weight:bold; text-transform:uppercase; border-bottom:0.5pt solid #555; padding-bottom:1pt; margin-bottom:3pt;">
                        Honors &amp; Institutional Certifications
                    </div>
                    <ul style="margin:2pt 0; padding-left:14pt; font-size:9pt;">
                        ${d.certifications.map(c => `<li>${c}</li>`).join("")}
                    </ul>
                </div>
            </div>
        `;
    })
    .catch(err => {
        container.innerHTML = `<p style="color:#dc2626;">Error generating resume: ${err}</p>`;
    });
}

function printResume() {
    window.print();
}

/* ==========================================================================
   Tier 1 Feature Additions: Mobile Nav, Student Analytics, GitHub Audit, NBA Dossier
   ========================================================================== */

function switchMobileNav(viewId, el) {
    document.querySelectorAll(".mobile-nav-item").forEach(item => item.classList.remove("active"));
    if (el) el.classList.add("active");
    switchView(viewId);
}

// 1. Student Self-Analytics Modal & Radar Chart
function openStudentAnalyticsModal(userId) {
    const uid = userId || currentUserId || "usr-std-01";
    openModal("studentAnalyticsModal");
    const container = document.getElementById("studentAnalyticsBody");
    container.innerHTML = `<div style="text-align:center; padding:2rem; color:var(--text-muted);">🔄 Loading your personalized competency radar & velocity diagnostics...</div>`;

    fetch(`/api/v1/students/${uid}/analytics`, {
        headers: { "X-User-Id": uid }
    })
    .then(r => r.json())
    .then(res => {
        const d = res.data;
        if (!d) throw new Error("No analytics data found");

        const radarSvg = renderRadarChartSvg(d.radar_competencies);

        container.innerHTML = `
            <!-- Top Summary Banner -->
            <div style="background:#f0f9ff; border:1px solid #bae6fd; border-radius:8px; padding:1rem; margin-bottom:1.25rem; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.75rem;">
                <div>
                    <strong style="color:#0369a1; font-size:1.05rem;">${d.student.name}</strong>
                    <div style="font-size:0.8rem; color:#475569;">
                        Roll: ${d.student.roll_no} &middot; ${d.student.department} (${d.student.department_code}) &middot; Semester ${d.student.semester}
                    </div>
                </div>
                <div style="display:flex; gap:0.5rem;">
                    <span class="badge badge-success" style="font-size:0.8rem; padding:6px 12px;">${d.velocity.cohort_standing}</span>
                    <span class="badge badge-info" style="font-size:0.8rem; padding:6px 12px;">Mastery Index: ${d.velocity.overall_mastery_index}%</span>
                </div>
            </div>

            <!-- Main Diagnostics Grid: Radar + Velocity -->
            <div style="display:grid; grid-template-columns:1.1fr 0.9fr; gap:1.25rem; margin-bottom:1.25rem;">
                <!-- Radar Visualization -->
                <div class="card" style="margin:0; padding:1.25rem; text-align:center; background:#ffffff;">
                    <h4 style="margin:0 0 0.5rem 0; font-size:0.95rem; color:#0f172a;">🎯 6-Track Competency Radar</h4>
                    <div style="display:flex; justify-content:center; align-items:center;">
                        ${radarSvg}
                    </div>
                    <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.4rem; font-size:0.75rem; margin-top:0.75rem; text-align:left;">
                        ${d.radar_competencies.map(rc => `
                            <div style="display:flex; align-items:center; gap:6px;">
                                <span style="width:10px; height:10px; border-radius:50%; background:${rc.color}; display:inline-block;"></span>
                                <span style="font-weight:600; color:#334155;">${rc.track_code}:</span>
                                <span style="color:#0284c7; font-weight:700;">${rc.score}%</span>
                            </div>
                        `).join("")}
                    </div>
                </div>

                <!-- Learning Velocity KPIs -->
                <div style="display:flex; flex-direction:column; gap:0.75rem;">
                    <div class="card" style="margin:0; padding:1rem;">
                        <h4 style="margin:0 0 0.5rem 0; font-size:0.9rem; color:#0f172a;">⚡ Learning Velocity &amp; Badges</h4>
                        <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.6rem;">
                            <div style="background:#f8fafc; padding:0.6rem; border-radius:6px; border:1px solid #e2e8f0; text-align:center;">
                                <div style="font-size:1.25rem; font-weight:800; color:#0284c7;">${d.velocity.total_skill_badges}</div>
                                <div style="font-size:0.7rem; color:#64748b;">Verified Badges</div>
                            </div>
                            <div style="background:#f8fafc; padding:0.6rem; border-radius:6px; border:1px solid #e2e8f0; text-align:center;">
                                <div style="font-size:1.25rem; font-weight:800; color:#16a34a;">${d.velocity.quiz_pass_rate}</div>
                                <div style="font-size:0.7rem; color:#64748b;">Quiz Pass Rate</div>
                            </div>
                            <div style="background:#f8fafc; padding:0.6rem; border-radius:6px; border:1px solid #e2e8f0; text-align:center;">
                                <div style="font-size:1.25rem; font-weight:800; color:#f59e0b;">${d.velocity.current_streak_days} Days</div>
                                <div style="font-size:0.7rem; color:#64748b;">Active Streak</div>
                            </div>
                            <div style="background:#f8fafc; padding:0.6rem; border-radius:6px; border:1px solid #e2e8f0; text-align:center;">
                                <div style="font-size:1.25rem; font-weight:800; color:#8b5cf6;">Top ${100 - d.velocity.cohort_percentile}%</div>
                                <div style="font-size:0.7rem; color:#64748b;">Peer Percentile</div>
                            </div>
                        </div>
                    </div>

                    <!-- Active Milestones Urgency -->
                    <div class="card" style="margin:0; padding:1rem; flex:1;">
                        <h4 style="margin:0 0 0.4rem 0; font-size:0.9rem; color:#0f172a;">⏳ Active Milestones &amp; Deadlines</h4>
                        <div style="display:flex; flex-direction:column; gap:0.4rem;">
                            ${d.active_milestones.map(m => `
                                <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:6px; padding:0.5rem 0.75rem; font-size:0.78rem;">
                                    <div style="display:flex; justify-content:space-between; align-items:center;">
                                        <strong style="color:#0f172a;">${m.title}</strong>
                                        <span class="badge ${m.urgency === 'Urgent' ? 'badge-warning' : 'badge-info'}" style="font-size:0.65rem;">${m.days_remaining}d left</span>
                                    </div>
                                    <div style="font-size:0.72rem; color:#64748b; margin-top:2px;">
                                        ${m.project_name} &middot; Status: ${m.completion_status}
                                    </div>
                                </div>
                            `).join("")}
                        </div>
                    </div>
                </div>
            </div>

            <!-- AI Recommended Next Step -->
            <div style="background:linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%); border:1px solid #86efac; border-radius:8px; padding:1rem;">
                <div style="display:flex; align-items:flex-start; gap:0.75rem;">
                    <span style="font-size:1.5rem;">🤖</span>
                    <div style="flex:1;">
                        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
                            <strong style="color:#15803d; font-size:0.95rem;">AI Career Advisor Recommendation:</strong>
                            <span class="badge badge-success" style="font-size:0.72rem;">${d.ai_recommendation.skill_gain}</span>
                        </div>
                        <div style="font-size:0.85rem; font-weight:700; color:#0f172a; margin:4px 0 2px 0;">
                            ${d.ai_recommendation.recommended_module}
                        </div>
                        <div style="font-size:0.8rem; color:#334155; line-height:1.4;">
                            ${d.ai_recommendation.rationale}
                        </div>
                        <div style="margin-top:0.5rem;">
                            <button class="btn btn-primary btn-sm" onclick="closeModal('studentAnalyticsModal'); switchView('view-tracks');">
                                🚀 Jump to Module &amp; Start Practice
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
    })
    .catch(err => {
        container.innerHTML = `<div style="color:#dc2626; padding:1rem;">Error loading analytics: ${err}</div>`;
    });
}

function renderRadarChartSvg(competencies) {
    const size = 260;
    const center = size / 2;
    const radius = 95;
    const count = competencies.length;

    // Helper: angle in radians
    const getPoint = (index, valuePercent) => {
        const angle = (Math.PI * 2 / count) * index - Math.PI / 2;
        const dist = (valuePercent / 100) * radius;
        return {
            x: center + dist * Math.cos(angle),
            y: center + dist * Math.sin(angle)
        };
    };

    // Concentric grid rings (25%, 50%, 75%, 100%)
    let gridSvg = "";
    [25, 50, 75, 100].forEach(p => {
        const points = [];
        for (let i = 0; i < count; i++) {
            const pt = getPoint(i, p);
            points.push(`${pt.x},${pt.y}`);
        }
        gridSvg += `<polygon points="${points.join(" ")}" fill="none" stroke="#e2e8f0" stroke-width="1" />`;
    });

    // Radial spokes
    for (let i = 0; i < count; i++) {
        const outer = getPoint(i, 100);
        gridSvg += `<line x1="${center}" y1="${center}" x2="${outer.x}" y2="${outer.y}" stroke="#e2e8f0" stroke-width="1" stroke-dasharray="2,2" />`;
    }

    // Polygon of scores
    const polyPoints = competencies.map((c, i) => {
        const pt = getPoint(i, c.score);
    return `${pt.x},${pt.y}`;
    }).join(" ");

    // Circles at each data vertex
    const circlesSvg = competencies.map((c, i) => {
        const pt = getPoint(i, c.score);
    return `<circle cx="${pt.x}" cy="${pt.y}" r="4" fill="${c.color}" stroke="#ffffff" stroke-width="1.5" />`;
    }).join("");

    return `
        <svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" style="max-width:100%;">
            ${gridSvg}
            <polygon points="${polyPoints}" fill="rgba(2, 132, 199, 0.35)" stroke="#0284c7" stroke-width="2" />
            ${circlesSvg}
        </svg>
    `;
}

// 2. Automated GitHub Repository Quality Audit
function openGitHubVerifyModal() {
    openModal("githubVerifyModal");
}

function runGitHubAudit() {
    const input = document.getElementById("githubRepoInput");
    const resultsDiv = document.getElementById("githubAuditResults");
    const btn = document.getElementById("btnRunAudit");
    const url = input.value.trim();

    if (!url) {
        alert("Please enter a valid GitHub repository URL");
        return;
    }

    btn.disabled = true;
    btn.innerText = "⏳ Auditing Codebase...";
    resultsDiv.style.display = "block";
    resultsDiv.innerHTML = `<div style="text-align:center; padding:1.5rem; color:#64748b;">Scanning repository structure, commit history, AI tool integration and secret hygiene...</div>`;

    fetch("/api/v1/verify/github", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId || "usr-std-01"
        },
        body: JSON.stringify({ repo_url: url })
    })
    .then(r => r.json())
    .then(res => {
        btn.disabled = false;
        btn.innerText = "⚡ Run Audit";

        if (!res.data) {
            resultsDiv.innerHTML = `<div style="color:#dc2626; padding:1rem; background:#fee2e2; border-radius:6px;">${res.detail || "Verification failed."}</div>`;
            return;
        }

        const d = res.data;
        resultsDiv.innerHTML = `
            <!-- Score Overview Banner -->
            <div style="background:#f8fafc; border:1px solid #cbd5e1; border-radius:8px; padding:1.25rem; margin-bottom:1rem;">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem; margin-bottom:0.75rem;">
                    <div>
                        <div style="font-size:0.75rem; text-transform:uppercase; font-weight:700; color:#64748b;">Repository Verified:</div>
                        <a href="${d.repository.url}" target="_blank" style="font-size:1.05rem; font-weight:700; color:#0284c7; text-decoration:none;">${d.repository.owner}/${d.repository.name} ↗</a>
                    </div>
                    <div style="display:flex; align-items:center; gap:0.75rem;">
                        <div style="text-align:right;">
                            <div style="font-size:1.5rem; font-weight:800; color:${d.overall_score >= 80 ? '#16a34a' : '#0284c7'};">${d.overall_score}/100</div>
                            <div style="font-size:0.72rem; color:#64748b;">Quality Score</div>
                        </div>
                        <span class="badge ${d.is_verified ? 'badge-success' : 'badge-warning'}" style="font-size:0.8rem; padding:6px 12px;">
                            ${d.tier}
                        </span>
                    </div>
                </div>

                <!-- Animated Progress Bar -->
                <div style="background:#e2e8f0; border-radius:999px; height:8px; overflow:hidden; margin-bottom:0.75rem;">
                    <div style="background:linear-gradient(90deg, #0284c7 0%, #16a34a 100%); height:100%; width:${d.score_percent}%; transition:width 0.5s ease;"></div>
                </div>

                <!-- Cryptographic Stamp -->
                <div style="background:#ffffff; border:1px dashed #0284c7; border-radius:6px; padding:0.4rem 0.75rem; display:flex; justify-content:space-between; align-items:center; font-family:monospace; font-size:0.75rem; color:#0369a1;">
                    <span>🛡️ Provenance Stamp: <strong>${d.verification_stamp}</strong></span>
                    <span style="color:#16a34a; font-weight:700;">✓ ISO/IEC 42001 Audited</span>
                </div>
            </div>

            <!-- Rubric Checklist -->
            <div style="margin-bottom:1rem;">
                <h4 style="margin:0 0 0.5rem 0; font-size:0.9rem; color:#0f172a;">5-Point Automated Quality Rubric</h4>
                <div style="display:flex; flex-direction:column; gap:0.5rem;">
                    ${d.checklist.map(c => `
                        <div style="display:flex; justify-content:space-between; align-items:center; background:#ffffff; border:1px solid #e2e8f0; border-radius:6px; padding:0.6rem 0.85rem; font-size:0.82rem;">
                            <div style="display:flex; align-items:center; gap:8px;">
                                <span style="color:#16a34a; font-size:1.1rem; font-weight:bold;">✓</span>
                                <div>
                                    <strong style="color:#0f172a;">${c.check}</strong>
                                    <div style="font-size:0.72rem; color:#64748b;">${c.details}</div>
                                </div>
                            </div>
                            <span class="badge badge-info" style="font-size:0.75rem; font-weight:700;">${c.score}/${c.max_score} pts</span>
                        </div>
                    `).join("")}
                </div>
            </div>

            <!-- Detected AI Tools -->
            <div style="margin-bottom:1rem;">
                <h4 style="margin:0 0 0.4rem 0; font-size:0.85rem; color:#0f172a;">🤖 Detected AI Tools &amp; Frameworks in Repo:</h4>
                <div style="display:flex; gap:6px; flex-wrap:wrap;">
                    ${d.ai_tools_detected.map(tool => `
                        <span style="background:#e0f2fe; color:#0369a1; padding:4px 10px; border-radius:4px; font-weight:600; font-size:0.75rem;">
                            ✓ ${tool}
                        </span>
                    `).join("")}
                </div>
            </div>

            <!-- Recommendations -->
            <div style="background:#fefce8; border:1px solid #fef08a; border-radius:6px; padding:0.75rem; font-size:0.78rem; color:#854d0e;">
                <strong>💡 Recommendations for Production Readiness:</strong>
                <ul style="margin:4px 0 0 0; padding-left:1.2rem;">
                    ${d.recommendations.map(r => `<li>${r}</li>`).join("")}
                </ul>
            </div>
        `;
    })
    .catch(err => {
        btn.disabled = false;
        btn.innerText = "⚡ Run Audit";
        resultsDiv.innerHTML = `<div style="color:#dc2626; padding:1rem;">Error running audit: ${err}</div>`;
    });
}

// 3. NBA & NAAC 1-Click Accreditation Report Modal
function openNbaReportModal() {
    openModal("nbaReportModal");
    const container = document.getElementById("nbaReportContent");
    container.innerHTML = `<div style="text-align:center; padding:2rem; color:var(--text-muted);">🔄 Preparing official NBA / NAAC compliance dossier...</div>`;

    fetch("/api/v1/hod/reports/nba-summary?branch=dept-ai-01&semester=3", {
        headers: { "X-User-Id": currentUserId || "usr-val-01" }
    })
    .then(r => r.json())
    .then(res => {
        const d = res.data;
        if (!d) throw new Error("No accreditation data available");

        const crit = d.criteria_evidence;

        container.innerHTML = `
            <div style="background:#eff6ff; border:1px solid #bfdbfe; border-radius:8px; padding:1rem; margin-bottom:1.25rem;">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                    <div>
                        <strong style="color:#1e40af; font-size:1.05rem;">${d.institution}</strong>
                        <div style="font-size:0.8rem; color:#3b82f6;">
                            Department of ${d.department.name} (${d.department.code}) &middot; ${d.accreditation_cycle}
                        </div>
                    </div>
                    <span class="badge badge-success" style="font-size:0.8rem; padding:6px 12px;">100% Conforming</span>
                </div>
            </div>

            <!-- NBA 2.2 Table -->
            <div class="card" style="margin-bottom:1rem; padding:1rem;">
                <h4 style="margin:0 0 0.4rem 0; font-size:0.95rem; color:#0f172a;">${crit.nba_criterion_2_2.criterion}</h4>
                <p style="font-size:0.8rem; color:#64748b; margin:0 0 0.75rem 0;">${crit.nba_criterion_2_2.mandate}</p>
                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(140px, 1fr)); gap:0.6rem; text-align:center;">
                    <div style="background:#f8fafc; padding:0.6rem; border-radius:6px; border:1px solid #e2e8f0;">
                        <div style="font-size:1.2rem; font-weight:800; color:#0284c7;">${crit.nba_criterion_2_2.active_projects}</div>
                        <div style="font-size:0.7rem; color:#64748b;">Active Repos</div>
                    </div>
                    <div style="background:#f8fafc; padding:0.6rem; border-radius:6px; border:1px solid #e2e8f0;">
                        <div style="font-size:1.2rem; font-weight:800; color:#16a34a;">${crit.nba_criterion_2_2.avg_evaluation_score}</div>
                        <div style="font-size:0.7rem; color:#64748b;">Mean Competency</div>
                    </div>
                    <div style="background:#f8fafc; padding:0.6rem; border-radius:6px; border:1px solid #e2e8f0;">
                        <div style="font-size:1.2rem; font-weight:800; color:#8b5cf6;">${crit.nba_criterion_2_2.industry_tools_mapped.length} Tools</div>
                        <div style="font-size:0.7rem; color:#64748b;">AI Stacks Verified</div>
                    </div>
                    <div style="background:#f8fafc; padding:0.6rem; border-radius:6px; border:1px solid #e2e8f0;">
                        <div style="font-size:1.2rem; font-weight:800; color:#10b981;">100%</div>
                        <div style="font-size:0.7rem; color:#64748b;">Compliance</div>
                    </div>
                </div>
            </div>

            <!-- NAAC 2.6 PO Attainment Matrix -->
            <div class="card" style="margin-bottom:1rem; padding:1rem;">
                <h4 style="margin:0 0 0.4rem 0; font-size:0.95rem; color:#0f172a;">${crit.naac_criterion_2_6.criterion}</h4>
                <p style="font-size:0.8rem; color:#64748b; margin:0 0 0.75rem 0;">${crit.naac_criterion_2_6.mandate}</p>
                <div style="overflow-x:auto;">
                    <table style="width:100%; font-size:0.8rem; border-collapse:collapse;">
                        <thead>
                            <tr style="background:#f1f5f9; text-align:left;">
                                <th style="padding:6px 10px; border-bottom:1px solid #cbd5e1;">Program Outcome (PO)</th>
                                <th style="padding:6px 10px; border-bottom:1px solid #cbd5e1;">Target</th>
                                <th style="padding:6px 10px; border-bottom:1px solid #cbd5e1;">Attained</th>
                                <th style="padding:6px 10px; border-bottom:1px solid #cbd5e1;">Attainment Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${crit.naac_criterion_2_6.po_breakdown.map(po => `
                                <tr>
                                    <td style="padding:6px 10px; border-bottom:1px solid #e2e8f0; font-weight:600;">${po.po}</td>
                                    <td style="padding:6px 10px; border-bottom:1px solid #e2e8f0;">${po.target}</td>
                                    <td style="padding:6px 10px; border-bottom:1px solid #e2e8f0; font-weight:700; color:#0284c7;">${po.attained}</td>
                                    <td style="padding:6px 10px; border-bottom:1px solid #e2e8f0;">
                                        <span class="badge badge-success" style="font-size:0.7rem;">${po.status}</span>
                                    </td>
                                </tr>
                            `).join("")}
                        </tbody>
                    </table>
                </div>
            </div>
        `;
    })
    .catch(err => {
        container.innerHTML = `<div style="color:#dc2626; padding:1rem;">Error loading accreditation report: ${err}</div>`;
    });
}

function printOfficialNbaDossier() {
    window.open("/api/v1/hod/reports/nba-export?semester=3", "_blank");
}

/* ==========================================================================
   SYSTEMS ARCHITECTURE, FOUNDATION LAYERS & LLD BLUEPRINTS STUDIO
   Adopted from Scaler Masterclass 'How to Crack AI Roles' by Saurabh Kango
   ========================================================================== */

let architectureDataCache = null;
let currentArchSubtab = "floors";

function loadArchitectureStudio() {
    const container = document.getElementById("archFloorsContainer");
    if (!architectureDataCache) {
        if (container) container.innerHTML = `<div style="text-align:center; padding:2rem; color:#64748b;">Loading Systems Architecture &amp; Foundation Models...</div>`;
        fetch("/api/v1/architecture/overview", {
            headers: { "X-User-Id": currentUserId }
        })
        .then(r => r.json())
        .then(res => {
            if (res.status === "success" && res.data) {
                architectureDataCache = res.data;
                switchArchSubtab(currentArchSubtab);
            } else {
                if (container) container.innerHTML = `<div style="color:#dc2626; padding:1.5rem;">Failed to load architecture specifications.</div>`;
            }
        })
        .catch(err => {
            if (container) container.innerHTML = `<div style="color:#dc2626; padding:1.5rem;">Error loading architecture overview: ${err}</div>`;
        });
    } else {
        switchArchSubtab(currentArchSubtab);
    }
}

function switchArchSubtab(tabName) {
    currentArchSubtab = tabName;
    const subtabs = ["floors", "hld", "lld", "industry", "artifacts"];
    subtabs.forEach(t => {
        const btn = document.getElementById(`subtab-arch-${t}`);
        const panel = document.getElementById(`arch-panel-${t}`);
        if (btn) {
            if (t === tabName) {
                btn.className = "btn btn-primary btn-sm";
            } else {
                btn.className = "btn btn-outline btn-sm";
            }
        }
        if (panel) {
            panel.style.display = (t === tabName) ? "block" : "none";
        }
    });

    if (!architectureDataCache) return;

    if (tabName === "floors") renderArchFloors(architectureDataCache);
    if (tabName === "hld") renderArchHld(architectureDataCache);
    if (tabName === "lld") renderArchLld(architectureDataCache);
    if (tabName === "industry") renderArchIndustry(architectureDataCache);
    if (tabName === "artifacts") renderArchArtifacts(architectureDataCache);
}

// 1. Render 3-Floor Foundation & 4-Layer Stack
function renderArchFloors(data) {
    const container = document.getElementById("archFloorsContainer");
    if (!container) return;

    const fModel = data.three_floor_foundation;
    const rStack = data.four_layer_responsibility_stack;

    let html = `
        <div style="background:white; border-radius:12px; border:1px solid #e2e8f0; padding:1.5rem; margin-bottom:1.5rem; box-shadow:0 1px 3px rgba(0,0,0,0.05);">
            <div style="margin-bottom:1.5rem;">
                <h3 style="font-size:1.3rem; color:#0f2747; margin:0 0 0.25rem 0; font-weight:800;">
                    ${escHtml(fModel.title)}
                </h3>
                <p style="color:#64748b; font-size:0.9rem; margin:0;">
                    ${escHtml(fModel.description)}
                </p>
            </div>

            <!-- Visual 3-Floor Tower (Floor 3 at top, Floor 1 at bottom) -->
            <div style="display:flex; flex-direction:column; gap:1.25rem; margin-bottom:2rem;">
    `;

    // Reverse floors to show Floor 3 at the top and Floor 1 at the foundation
    const reversedFloors = [...fModel.floors].reverse();
    reversedFloors.forEach(floor => {
        html += `
            <div style="border:2px solid ${floor.color}; border-radius:10px; background:#fafbfc; overflow:hidden; transition:transform 0.15s ease;">
                <div style="background:${floor.color}; color:white; padding:0.75rem 1.25rem; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                    <div>
                        <span style="background:rgba(255,255,255,0.25); color:white; font-size:0.72rem; font-weight:800; padding:2px 8px; border-radius:12px; margin-right:8px; text-transform:uppercase;">
                            FLOOR 0${floor.floor_number}
                        </span>
                        <strong style="font-size:1.05rem;">${escHtml(floor.name)}</strong>
                        <span style="opacity:0.9; font-size:0.85rem; margin-left:8px;">&mdash; ${escHtml(floor.subtitle)}</span>
                    </div>
                    <span style="background:white; color:${floor.color}; font-size:0.72rem; font-weight:800; padding:3px 10px; border-radius:12px;">
                        ${escHtml(floor.tag)}
                    </span>
                </div>
                <div style="padding:1.25rem;">
                    <p style="margin:0 0 1rem 0; font-size:0.88rem; color:#334155; font-weight:600;">
                        ${escHtml(floor.summary)}
                    </p>
                    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:0.75rem; margin-bottom:1rem;">
                        ${floor.topics.map(t => `
                            <div style="background:white; border:1px solid #e2e8f0; border-radius:6px; padding:0.75rem;">
                                <div style="font-weight:700; color:#0f2747; font-size:0.84rem; margin-bottom:0.25rem;">
                                    📌 ${escHtml(t.title)}
                                </div>
                                <div style="font-size:0.78rem; color:#64748b; line-height:1.4;">
                                    ${escHtml(t.details)}
                                </div>
                            </div>
                        `).join("")}
                    </div>

                    <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.75rem; font-size:0.8rem;">
                        <div style="background:#fff1f2; border:1px solid #fecdd3; border-radius:6px; padding:0.6rem 0.75rem; color:#9f1239;">
                            <strong>⚠️ Critical Trap to Avoid:</strong> ${escHtml(floor.trap_to_avoid)}
                        </div>
                        <div style="background:#f0fdf4; border:1px solid #bbf7d0; border-radius:6px; padding:0.6rem 0.75rem; color:#166534;">
                            <strong>🎓 JDCOEM Curriculum Alignment:</strong> ${escHtml(floor.jdcoem_alignment)}
                        </div>
                    </div>
                </div>
            </div>
        `;
    });

    html += `
            </div>

            <!-- The 4-Layer Responsibility Stack Section -->
            <div style="margin-top:2.5rem; padding-top:2rem; border-top:2px dashed #cbd5e1;">
                <div style="margin-bottom:1.25rem;">
                    <div style="display:inline-block; font-size:0.72rem; font-weight:800; background:#eff6ff; color:#1d4ed8; padding:3px 8px; border-radius:12px; text-transform:uppercase; margin-bottom:0.25rem;">
                        Engineering Role Model
                    </div>
                    <h4 style="font-size:1.15rem; color:#0f2747; margin:0 0 0.25rem 0; font-weight:800;">
                        ${escHtml(rStack.title)}
                    </h4>
                    <p style="color:#64748b; font-size:0.85rem; margin:0;">
                        ${escHtml(rStack.description)}
                    </p>
                </div>

                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(260px, 1fr)); gap:1rem;">
    `;

    rStack.layers.forEach(layer => {
        html += `
            <div style="background:white; border:1px solid #e2e8f0; border-top:4px solid ${layer.color}; border-radius:8px; padding:1.25rem; box-shadow:0 1px 2px rgba(0,0,0,0.04);">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
                    <span style="font-size:0.72rem; font-weight:800; color:#64748b;">TIER 0${layer.layer_number}</span>
                    <span style="background:${layer.color}; color:white; font-size:0.68rem; font-weight:700; padding:2px 6px; border-radius:10px;">
                        ${escHtml(layer.badge)}
                    </span>
                </div>
                <h5 style="font-size:1rem; color:#0f2747; margin:0 0 0.25rem 0; font-weight:700;">
                    ${escHtml(layer.name)}
                </h5>
                <div style="font-size:0.75rem; color:#64748b; font-style:italic; margin-bottom:0.75rem;">
                    ${escHtml(layer.focus)}
                </div>
                <ul style="margin:0; padding-left:1.2rem; font-size:0.78rem; color:#334155; line-height:1.5;">
                    ${layer.responsibilities.map(r => `<li style="margin-bottom:0.35rem;">${escHtml(r)}</li>`).join("")}
                </ul>
            </div>
        `;
    });

    html += `
                </div>
            </div>
        </div>
    `;

    container.innerHTML = html;
}

// 2. Render High-Level Design (HLD) 4-Stage Pipeline
function renderArchHld(data) {
    const container = document.getElementById("archHldContainer");
    if (!container) return;

    const hld = data.high_level_design;

    let html = `
        <div style="background:white; border-radius:12px; border:1px solid #e2e8f0; padding:1.5rem; margin-bottom:1.5rem; box-shadow:0 1px 3px rgba(0,0,0,0.05);">
            <div style="margin-bottom:1.5rem;">
                <h3 style="font-size:1.3rem; color:#0f2747; margin:0 0 0.25rem 0; font-weight:800;">
                    ${escHtml(hld.title)}
                </h3>
                <p style="color:#64748b; font-size:0.9rem; margin:0 0 1rem 0;">
                    Every production AI system must enforce deterministic boundaries around stochastic LLM calls.
                </p>
                
                <!-- Weak vs Strong AI Comparison Card -->
                <div style="display:grid; grid-template-columns:1fr 1fr; gap:1rem; margin-bottom:1.5rem; font-size:0.84rem;">
                    <div style="background:#fff1f2; border:1px solid #fecdd3; border-radius:8px; padding:0.9rem;">
                        <strong style="color:#e11d48; display:block; margin-bottom:0.3rem;">❌ Weak AI Engineering (Toy Pattern):</strong>
                        <code style="background:white; padding:3px 6px; border-radius:4px; color:#be123c; font-size:0.8rem; display:block; margin-bottom:0.4rem;">
                            ${escHtml(hld.philosophy.weak_ai_pattern)}
                        </code>
                        <span style="color:#881337; font-size:0.78rem;">Zero context retrieval, zero validation, zero safety gates, zero observability. Fails immediately under enterprise load.</span>
                    </div>
                    <div style="background:#f0fdf4; border:1px solid #bbf7d0; border-radius:8px; padding:0.9rem;">
                        <strong style="color:#15803d; display:block; margin-bottom:0.3rem;">✅ Strong AI Systems Engineering (Production Pattern):</strong>
                        <code style="background:white; padding:6px 8px; border-radius:4px; color:#166534; font-size:0.75rem; display:block; margin-bottom:0.4rem; word-break:break-word; white-space:normal; line-height:1.45;">
                            ${escHtml(hld.philosophy.strong_ai_pattern)}
                        </code>
                        <span style="color:#14532d; font-size:0.78rem;">${escHtml(hld.philosophy.golden_rule)}</span>
                    </div>
                </div>
            </div>

            <!-- The 4-Stage Production Pipeline Flowchart -->
            <div style="margin-bottom:2rem;">
                <h4 style="font-size:1.05rem; color:#0f2747; margin-bottom:0.75rem; font-weight:700;">
                    The 4 Production Architecture Stages:
                </h4>
                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:1rem;">
    `;

    hld.stages.forEach(stage => {
        html += `
            <div style="border:1px solid #e2e8f0; border-top:4px solid ${stage.color}; border-radius:8px; background:#f8fafc; padding:1.2rem; display:flex; flex-direction:column; justify-content:space-between;">
                <div>
                    <div style="display:flex; align-items:center; gap:0.5rem; margin-bottom:0.5rem;">
                        <span style="font-size:1.4rem;">${stage.icon}</span>
                        <div>
                            <span style="font-size:0.68rem; font-weight:800; color:#64748b; text-transform:uppercase;">STAGE 0${stage.stage_number}</span>
                            <h5 style="margin:0; font-size:0.95rem; color:#0f2747; font-weight:700;">${escHtml(stage.name)}</h5>
                        </div>
                    </div>
                    <div style="display:flex; flex-direction:column; gap:0.6rem; margin:1rem 0;">
                        ${stage.steps.map(step => `
                            <div style="background:white; border:1px solid #e2e8f0; border-radius:6px; padding:0.6rem;">
                                <div style="font-size:0.78rem; font-weight:700; color:#1e293b; margin-bottom:2px;">
                                    ${escHtml(step.step_id)} ${escHtml(step.name)}
                                </div>
                                <div style="font-size:0.74rem; color:#64748b; line-height:1.35; margin-bottom:4px;">
                                    ${escHtml(step.action)}
                                </div>
                                <div style="font-size:0.7rem; font-family:monospace; background:#f1f5f9; padding:2px 6px; border-radius:3px; color:#0369a1;">
                                    ${escHtml(step.contract)}
                                </div>
                            </div>
                        `).join("")}
                    </div>
                </div>
                <div style="background:#fffbeb; border:1px solid #fef3c7; border-radius:6px; padding:0.5rem 0.65rem; font-size:0.74rem; color:#92400e;">
                    <strong>🛡️ Mitigation:</strong> ${escHtml(stage.failure_mitigation)}
                </div>
            </div>
        `;
    });

    html += `
                </div>
            </div>

            <!-- The 6 Cross-Cutting Operational Controls -->
            <div style="margin-top:2.5rem; padding-top:2rem; border-top:2px dashed #cbd5e1;">
                <div style="margin-bottom:1.25rem;">
                    <div style="display:inline-block; font-size:0.72rem; font-weight:800; background:#f1f5f9; color:#475569; padding:3px 8px; border-radius:12px; text-transform:uppercase; margin-bottom:0.25rem;">
                        Cross-Cutting Infrastructure
                    </div>
                    <h4 style="font-size:1.15rem; color:#0f2747; margin:0 0 0.25rem 0; font-weight:800;">
                        The 6 Cross-Cutting Operational Controls
                    </h4>
                    <p style="color:#64748b; font-size:0.85rem; margin:0;">
                        These 6 continuous operational guardrails must span across all stages of every production system.
                    </p>
                </div>

                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(300px, 1fr)); gap:1rem;">
    `;

    hld.cross_cutting_controls.forEach(ctrl => {
        html += `
            <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:1rem;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.4rem;">
                    <span style="font-family:monospace; font-weight:800; font-size:0.78rem; color:#0284c7; background:#e0f2fe; padding:2px 6px; border-radius:4px;">
                        ${escHtml(ctrl.id)}
                    </span>
                    <strong style="font-size:0.88rem; color:#0f2747;">${escHtml(ctrl.name)}</strong>
                </div>
                <p style="font-size:0.78rem; color:#475569; margin:0 0 0.6rem 0; line-height:1.4;">
                    ${escHtml(ctrl.description)}
                </p>
                <div style="background:white; border:1px solid #cbd5e1; border-radius:4px; padding:0.4rem 0.6rem; font-size:0.73rem; color:#0f172a;">
                    <strong>Target SLA / Metric:</strong> ${escHtml(ctrl.metric)}
                </div>
            </div>
        `;
    });

    html += `
                </div>
            </div>
        </div>
    `;

    container.innerHTML = html;
}

// 3. Render 4 LLD Production Blueprints
function renderArchLld(data) {
    const container = document.getElementById("archLldContainer");
    if (!container) return;

    const patterns = data.low_level_design_patterns;

    let html = `
        <div style="background:white; border-radius:12px; border:1px solid #e2e8f0; padding:1.5rem; margin-bottom:1.5rem; box-shadow:0 1px 3px rgba(0,0,0,0.05);">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1.5rem; flex-wrap:wrap; gap:1rem;">
                <div>
                    <h3 style="font-size:1.3rem; color:#0f2747; margin:0 0 0.25rem 0; font-weight:800;">
                        Low-Level Design (LLD): 4 Production Pipeline Blueprints
                    </h3>
                    <p style="color:#64748b; font-size:0.9rem; margin:0;">
                        Reusable, production-proven pipeline architectures with data contracts, sequence flows, and copyable Python starter templates.
                    </p>
                </div>
            </div>

            <div style="display:grid; grid-template-columns:1fr; gap:1.5rem;">
    `;

    patterns.forEach(p => {
        html += `
            <div style="border:1px solid #e2e8f0; border-radius:10px; background:#f8fafc; overflow:hidden;">
                <div style="background:#0f2747; color:white; padding:1rem 1.25rem; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                    <div>
                        <span style="background:#0284c7; color:white; font-family:monospace; font-size:0.75rem; font-weight:800; padding:2px 8px; border-radius:4px; margin-right:8px;">
                            ${escHtml(p.code)}
                        </span>
                        <strong style="font-size:1.05rem;">${escHtml(p.name)}</strong>
                    </div>
                    <div style="display:flex; gap:0.5rem; align-items:center;">
                        <span style="background:rgba(255,255,255,0.15); color:#6ee7b7; font-size:0.72rem; padding:3px 8px; border-radius:12px;">
                            ${escHtml(p.category)}
                        </span>
                        <button class="btn btn-sm" style="background:#10b981; color:white; font-weight:700; border:none; padding:4px 10px; border-radius:4px; font-size:0.75rem;" onclick="openLldCodeModal('${p.code}')">
                            📋 View &amp; Copy Code
                        </button>
                    </div>
                </div>

                <div style="padding:1.25rem;">
                    <p style="margin:0 0 1rem 0; font-size:0.86rem; color:#334155; line-height:1.45;">
                        ${escHtml(p.description)}
                    </p>

                    <!-- Target Use Cases -->
                    <div style="margin-bottom:1rem; display:flex; gap:0.5rem; align-items:center; flex-wrap:wrap;">
                        <span style="font-size:0.78rem; font-weight:700; color:#64748b;">Target Use Cases:</span>
                        ${p.use_cases.map(u => `<span style="background:#e0f2fe; color:#0369a1; font-size:0.74rem; font-weight:600; padding:2px 8px; border-radius:12px;">${escHtml(u)}</span>`).join("")}
                    </div>

                    <!-- 2 Columns: Components & Data Flow -->
                    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(320px, 1fr)); gap:1rem; margin-bottom:1rem;">
                        <div style="background:white; border:1px solid #e2e8f0; border-radius:6px; padding:0.9rem;">
                            <strong style="font-size:0.84rem; color:#0f2747; display:block; margin-bottom:0.5rem;">🧩 Architecture Components:</strong>
                            <div style="display:flex; flex-direction:column; gap:0.4rem;">
                                ${p.components.map(c => `
                                    <div style="font-size:0.78rem; color:#334155; border-bottom:1px solid #f1f5f9; padding-bottom:0.3rem;">
                                        <code style="font-weight:700; color:#0284c7;">${escHtml(c.name)}</code>: ${escHtml(c.role)}
                                    </div>
                                `).join("")}
                            </div>
                        </div>

                        <div style="background:white; border:1px solid #e2e8f0; border-radius:6px; padding:0.9rem;">
                            <strong style="font-size:0.84rem; color:#0f2747; display:block; margin-bottom:0.5rem;">🔄 End-to-End Data Flow:</strong>
                            <ol style="margin:0; padding-left:1.2rem; font-size:0.78rem; color:#334155; line-height:1.45;">
                                ${p.data_flow.map(step => `<li style="margin-bottom:0.25rem;">${escHtml(step)}</li>`).join("")}
                            </ol>
                        </div>
                    </div>

                    <!-- Production Benchmarks & SLAs -->
                    <div style="background:#f1f5f9; border-radius:6px; padding:0.75rem 1rem; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.75rem; font-size:0.78rem;">
                        <div>
                            <strong style="color:#0f2747;">Production SLA Targets:</strong>
                        </div>
                        <div style="display:flex; gap:1.25rem; flex-wrap:wrap;">
                            ${Object.entries(p.benchmarks).map(([k, v]) => `
                                <div>
                                    <span style="color:#64748b; text-transform:capitalize;">${escHtml(k.replace(/_/g, ' '))}:</span>
                                    <strong style="color:#0369a1; margin-left:4px;">${escHtml(v)}</strong>
                                </div>
                            `).join("")}
                        </div>
                    </div>
                </div>
            </div>
        `;
    });

    html += `
            </div>
        </div>
    `;

    container.innerHTML = html;
}

// 4. Render 7 Big-Tech Industry Patterns
function renderArchIndustry(data) {
    const container = document.getElementById("archIndustryContainer");
    if (!container) return;

    const patterns = data.industry_company_patterns;

    let html = `
        <div style="background:white; border-radius:12px; border:1px solid #e2e8f0; padding:1.5rem; margin-bottom:1.5rem; box-shadow:0 1px 3px rgba(0,0,0,0.05);">
            <div style="margin-bottom:1.5rem;">
                <h3 style="font-size:1.3rem; color:#0f2747; margin:0 0 0.25rem 0; font-weight:800;">
                    7 Big-Tech Architectural Patterns &amp; Capstone Translations
                </h3>
                <p style="color:#64748b; font-size:0.9rem; margin:0;">
                    Real-world engineering patterns decoded from Google, Meta, Microsoft, Netflix, Tesla, OpenAI, and Anthropic, 
                    mapped directly to accessible student capstone projects across our 6 autonomous tracks.
                </p>
            </div>

            <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(320px, 1fr)); gap:1.25rem;">
    `;

    patterns.forEach(p => {
        html += `
            <div style="border:1px solid #e2e8f0; border-radius:8px; background:#f8fafc; padding:1.25rem; display:flex; flex-direction:column; justify-content:space-between;">
                <div>
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
                        <h4 style="margin:0; font-size:1.15rem; color:#0f2747; font-weight:800;">
                            🏢 ${escHtml(p.company)}
                        </h4>
                        <span style="font-size:0.72rem; font-weight:700; background:#e0f2fe; color:#0369a1; padding:2px 8px; border-radius:12px;">
                            ${escHtml(p.philosophy)}
                        </span>
                    </div>

                    <p style="font-size:0.82rem; color:#334155; line-height:1.45; margin:0 0 0.75rem 0; font-weight:600;">
                        ${escHtml(p.core_pattern)}
                    </p>

                    <div style="margin-bottom:0.75rem;">
                        <strong style="font-size:0.76rem; color:#64748b; text-transform:uppercase; display:block; margin-bottom:0.3rem;">Engineering Mechanisms:</strong>
                        <ul style="margin:0; padding-left:1.1rem; font-size:0.76rem; color:#475569; line-height:1.4;">
                            ${p.key_mechanisms.map(m => `<li style="margin-bottom:0.25rem;">${escHtml(m)}</li>`).join("")}
                        </ul>
                    </div>
                </div>

                <div style="background:#eff6ff; border:1px solid #bfdbfe; border-radius:6px; padding:0.65rem 0.8rem; font-size:0.78rem; color:#1e40af; margin-top:0.5rem;">
                    <strong>🎓 JDCOEM Capstone Translation:</strong><br>
                    ${escHtml(p.jdcoem_student_translation)}
                </div>
            </div>
        `;
    });

    html += `
            </div>
        </div>
    `;

    container.innerHTML = html;
}

// 5. Render 7 Mandatory Portfolio Artifacts & Spec Builder
function renderArchArtifacts(data) {
    const container = document.getElementById("archArtifactsContainer");
    if (!container) return;

    const rubric = data.portfolio_seven_artifacts;

    // First fetch current student's active project
    fetch("/api/v1/student-projects/current", {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(pRes => {
        const activeProject = pRes.data;

        let html = `
            <div style="background:white; border-radius:12px; border:1px solid #e2e8f0; padding:1.5rem; margin-bottom:1.5rem; box-shadow:0 1px 3px rgba(0,0,0,0.05);">
                <div style="margin-bottom:1.5rem;">
                    <div style="display:inline-block; font-size:0.72rem; font-weight:800; background:#fef3c7; color:#92400e; padding:3px 8px; border-radius:12px; text-transform:uppercase; margin-bottom:0.25rem;">
                        High-Impact Portfolio Standard
                    </div>
                    <h3 style="font-size:1.3rem; color:#0f2747; margin:0 0 0.25rem 0; font-weight:800;">
                        ${escHtml(rubric.title)}
                    </h3>
                    <p style="color:#64748b; font-size:0.9rem; margin:0;">
                        ${escHtml(rubric.rationale)}
                    </p>
                </div>

                <!-- 7 Artifacts Standards Grid -->
                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:1rem; margin-bottom:2rem;">
        `;

        rubric.artifacts.forEach(art => {
            html += `
                <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:1rem;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.4rem;">
                        <span style="font-size:1.2rem;">${art.icon}</span>
                        <span style="font-family:monospace; font-size:0.72rem; font-weight:700; color:#0284c7; background:#e0f2fe; padding:2px 6px; border-radius:4px;">
                            ${escHtml(art.id)}
                        </span>
                    </div>
                    <h5 style="margin:0 0 0.4rem 0; font-size:0.92rem; color:#0f2747; font-weight:700;">
                        ${escHtml(art.name)}
                    </h5>
                    <ul style="margin:0 0 0.6rem 0; padding-left:1.1rem; font-size:0.74rem; color:#475569; line-height:1.4;">
                        ${art.required_fields.map(f => `<li>${escHtml(f)}</li>`).join("")}
                    </ul>
                    <div style="font-size:0.72rem; color:#0f172a; background:white; border:1px solid #e2e8f0; border-radius:4px; padding:0.4rem 0.5rem;">
                        <strong>Evaluation Standard:</strong> ${escHtml(art.evaluation_criteria)}
                    </div>
                </div>
            `;
        });

        html += `
                </div>
        `;

        // If student has an active project, render the interactive 7-Artifact Spec Form
        if (activeProject) {
            html += `
                <div style="margin-top:2rem; padding-top:2rem; border-top:2px dashed #cbd5e1;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1.25rem; flex-wrap:wrap; gap:0.5rem;">
                        <div>
                            <span style="font-size:0.72rem; font-weight:800; background:#dcfce7; color:#15803d; padding:2px 8px; border-radius:10px; text-transform:uppercase;">
                                Active Project
                            </span>
                            <h4 style="margin:0.25rem 0 0 0; font-size:1.15rem; color:#0f2747; font-weight:800;">
                                📋 7-Artifact Architecture Specification Builder
                            </h4>
                            <div style="font-size:0.82rem; color:#64748b;">
                                Project: <strong>${escHtml(activeProject.title)}</strong> (ID: ${escHtml(activeProject.id)})
                            </div>
                        </div>
                        <div id="archSpecReadinessBadge" style="text-align:right;">
                            <!-- Populated after fetching spec -->
                            <span style="font-size:0.8rem; color:#64748b;">Checking specification readiness...</span>
                        </div>
                    </div>

                    <form id="archSpecForm" onsubmit="submitStudentArchitectureSpec(event, '${activeProject.id}')" style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:1.5rem;">
                        <div style="margin-bottom:1.25rem;">
                            <label style="display:block; font-size:0.84rem; font-weight:700; color:#0f2747; margin-bottom:0.35rem;">
                                Select Primary LLD Architecture Blueprint: *
                            </label>
                            <select id="spec_lld_pattern" class="form-control" required style="width:100%; max-width:500px; padding:8px 12px; border-radius:6px; border:1px solid #cbd5e1; font-size:0.84rem;">
                                <option value="LLD-RAG-EVAL">LLD-RAG-EVAL: Production RAG with Continuous Evaluation Pipeline</option>
                                <option value="LLD-WORKFLOW-AUTO">LLD-WORKFLOW-AUTO: Deterministic Business Workflow Automation</option>
                                <option value="LLD-CONSTRAINED-AGENT">LLD-CONSTRAINED-AGENT: Constrained Agentic System with Tool Guardrails</option>
                                <option value="LLD-PAPER-TO-PROD">LLD-PAPER-TO-PROD: Research Paper to Production Deployment Pipeline</option>
                            </select>
                        </div>

                        <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(320px, 1fr)); gap:1rem; margin-bottom:1.25rem;">
                            <div>
                                <label style="display:block; font-size:0.8rem; font-weight:700; color:#0f2747; margin-bottom:0.25rem;">
                                    1. Problem Statement &amp; User Context: *
                                </label>
                                <textarea id="spec_art_01" class="form-control" rows="3" required placeholder="User persona, quantified pain point (e.g. 40 hours lost per week), why deterministic code alone is not enough..." style="width:100%; padding:8px; border-radius:6px; border:1px solid #cbd5e1; font-size:0.8rem;"></textarea>
                            </div>
                            <div>
                                <label style="display:block; font-size:0.8rem; font-weight:700; color:#0f2747; margin-bottom:0.25rem;">
                                    2. Architecture Blueprint (HLD + LLD Dataflow): *
                                </label>
                                <textarea id="spec_art_02" class="form-control" rows="3" required placeholder="Input Layer -> Retrieval/Ranking -> Model Execution -> Validation/Output pipeline description..." style="width:100%; padding:8px; border-radius:6px; border:1px solid #cbd5e1; font-size:0.8rem;"></textarea>
                            </div>
                            <div>
                                <label style="display:block; font-size:0.8rem; font-weight:700; color:#0f2747; margin-bottom:0.25rem;">
                                    3. Conscious Technical Trade-Offs: *
                                </label>
                                <textarea id="spec_art_03" class="form-control" rows="3" required placeholder="Explicit trade-offs made: e.g. Speed vs. Depth, Self-hosted local model vs. API, Chunk size vs. Token limit..." style="width:100%; padding:8px; border-radius:6px; border:1px solid #cbd5e1; font-size:0.8rem;"></textarea>
                            </div>
                            <div>
                                <label style="display:block; font-size:0.8rem; font-weight:700; color:#0f2747; margin-bottom:0.25rem;">
                                    4. Probabilistic Evaluation Suite &amp; Golden Set: *
                                </label>
                                <textarea id="spec_art_04" class="form-control" rows="3" required placeholder="Size of golden ground-truth test set (>=20), RAG Triad scores, precision@k, evaluation harness used..." style="width:100%; padding:8px; border-radius:6px; border:1px solid #cbd5e1; font-size:0.8rem;"></textarea>
                            </div>
                            <div>
                                <label style="display:block; font-size:0.8rem; font-weight:700; color:#0f2747; margin-bottom:0.25rem;">
                                    5. Failure Cases &amp; Graceful Degradation: *
                                </label>
                                <textarea id="spec_art_05" class="form-control" rows="3" required placeholder="Top 3 failure modes discovered, hallucination traps handled, and deterministic fallback paths..." style="width:100%; padding:8px; border-radius:6px; border:1px solid #cbd5e1; font-size:0.8rem;"></textarea>
                            </div>
                            <div>
                                <label style="display:block; font-size:0.8rem; font-weight:700; color:#0f2747; margin-bottom:0.25rem;">
                                    6. Latency &amp; Cost Budgets: *
                                </label>
                                <textarea id="spec_art_06" class="form-control" rows="3" required placeholder="Input/Output token profile, $/1,000 queries, P95 latency measurements (<2.0s), caching layer..." style="width:100%; padding:8px; border-radius:6px; border:1px solid #cbd5e1; font-size:0.8rem;"></textarea>
                            </div>
                        </div>

                        <div style="margin-bottom:1.5rem;">
                            <label style="display:block; font-size:0.8rem; font-weight:700; color:#0f2747; margin-bottom:0.25rem;">
                                7. Measurable Business Impact Metrics: *
                            </label>
                            <textarea id="spec_art_07" class="form-control" rows="2" required placeholder="Hard measurable outcome: e.g. 'Reduced manual triage time by 68%', '93% accuracy on 500 test cases'..." style="width:100%; padding:8px; border-radius:6px; border:1px solid #cbd5e1; font-size:0.8rem;"></textarea>
                        </div>

                        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                            <div style="font-size:0.75rem; color:#64748b;">
                                * All 7 artifacts are verified during Faculty Viva Voce and Capstone Milestone 5 Defense.
                            </div>
                            <button type="submit" id="saveArchSpecBtn" class="btn btn-primary" style="padding:8px 18px; font-weight:700;">
                                💾 Save &amp; Validate 7-Artifact Specification
                            </button>
                        </div>
                    </form>
                </div>
            `;
        } else {
            html += `
                <div style="margin-top:2rem; padding:1.25rem; background:#f0f9ff; border:1px solid #bae6fd; border-radius:8px; margin-bottom:1.5rem;">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                        <div>
                            <strong style="color:#0369a1; font-size:0.95rem;">💡 7-Artifact Architecture Sandbox (Interactive Practice Mode)</strong>
                            <p style="font-size:0.8rem; color:#0c4a6e; margin:0.2rem 0 0 0;">
                                Practice engineering your 7 production artifacts. Click below to load an exemplary production reference specification.
                            </p>
                        </div>
                        <div style="display:flex; gap:0.5rem;">
                            <button type="button" class="btn btn-outline btn-sm" style="background:white; font-size:0.75rem; color:#0284c7; font-weight:700;" onclick="loadPracticeReferenceSpec()">
                                🎯 Load Exemplary Production Reference
                            </button>
                            <button class="btn btn-primary btn-sm" style="font-size:0.75rem;" onclick="switchView('view-projects')">
                                Explore Project Bank &rarr;
                            </button>
                        </div>
                    </div>
                </div>

                <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:1.5rem;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1rem; flex-wrap:wrap; gap:0.5rem;">
                        <h4 style="margin:0; font-size:1.05rem; color:#0f2747; font-weight:800;">
                            Interactive 7-Artifact Practice Draft
                        </h4>
                        <div id="archSpecPracticeBadge">
                            <span class="badge badge-warning" style="font-size:0.75rem;">Draft / Sandbox</span>
                        </div>
                    </div>

                    <div style="margin-bottom:1.25rem;">
                        <label style="display:block; font-size:0.84rem; font-weight:700; color:#0f2747; margin-bottom:0.35rem;">
                            Select Primary LLD Architecture Blueprint:
                        </label>
                        <select id="practice_lld_pattern" class="form-control" style="width:100%; max-width:500px; padding:8px 12px; border-radius:6px; border:1px solid #cbd5e1; font-size:0.84rem;">
                            <option value="LLD-WORKFLOW-AUTO">LLD-WORKFLOW-AUTO: Deterministic Business Workflow Automation</option>
                            <option value="LLD-RAG-EVAL">LLD-RAG-EVAL: Production RAG with Continuous Evaluation Pipeline</option>
                            <option value="LLD-CONSTRAINED-AGENT">LLD-CONSTRAINED-AGENT: Constrained Agentic System with Tool Guardrails</option>
                            <option value="LLD-PAPER-TO-PROD">LLD-PAPER-TO-PROD: Research Paper to Production Deployment Pipeline</option>
                        </select>
                    </div>

                    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(320px, 1fr)); gap:1rem; margin-bottom:1.25rem;">
                        <div>
                            <label style="display:block; font-size:0.8rem; font-weight:700; color:#0f2747; margin-bottom:0.25rem;">
                                1. Problem Statement &amp; User Context:
                            </label>
                            <textarea id="practice_art_01" class="form-control" rows="3" placeholder="Target user persona, quantified pain point, why simple deterministic code is insufficient..." style="width:100%; padding:8px; border-radius:6px; border:1px solid #cbd5e1; font-size:0.8rem;"></textarea>
                        </div>
                        <div>
                            <label style="display:block; font-size:0.8rem; font-weight:700; color:#0f2747; margin-bottom:0.25rem;">
                                2. Architecture Blueprint (HLD + LLD Dataflow):
                            </label>
                            <textarea id="practice_art_02" class="form-control" rows="3" placeholder="Input Layer -> Retrieval/Ranking -> Model Execution -> Validation/Output pipeline..." style="width:100%; padding:8px; border-radius:6px; border:1px solid #cbd5e1; font-size:0.8rem;"></textarea>
                        </div>
                        <div>
                            <label style="display:block; font-size:0.8rem; font-weight:700; color:#0f2747; margin-bottom:0.25rem;">
                                3. Conscious Technical Trade-Offs:
                            </label>
                            <textarea id="practice_art_03" class="form-control" rows="3" placeholder="Explicit trade-offs made: Speed vs Accuracy, Self-hosted vs API, Chunk size..." style="width:100%; padding:8px; border-radius:6px; border:1px solid #cbd5e1; font-size:0.8rem;"></textarea>
                        </div>
                        <div>
                            <label style="display:block; font-size:0.8rem; font-weight:700; color:#0f2747; margin-bottom:0.25rem;">
                                4. Probabilistic Evaluation Suite &amp; Golden Set:
                            </label>
                            <textarea id="practice_art_04" class="form-control" rows="3" placeholder="Golden test set size (>=20), RAG Triad scores, automated test harness..." style="width:100%; padding:8px; border-radius:6px; border:1px solid #cbd5e1; font-size:0.8rem;"></textarea>
                        </div>
                        <div>
                            <label style="display:block; font-size:0.8rem; font-weight:700; color:#0f2747; margin-bottom:0.25rem;">
                                5. Failure Cases &amp; Graceful Degradation:
                            </label>
                            <textarea id="practice_art_05" class="form-control" rows="3" placeholder="Top 3 failure modes discovered, hallucination traps, deterministic fallbacks..." style="width:100%; padding:8px; border-radius:6px; border:1px solid #cbd5e1; font-size:0.8rem;"></textarea>
                        </div>
                        <div>
                            <label style="display:block; font-size:0.8rem; font-weight:700; color:#0f2747; margin-bottom:0.25rem;">
                                6. Latency &amp; Cost Budgets:
                            </label>
                            <textarea id="practice_art_06" class="form-control" rows="3" placeholder="Input/Output token profile, $/1k queries, P95 latency measurements (<2.0s)..." style="width:100%; padding:8px; border-radius:6px; border:1px solid #cbd5e1; font-size:0.8rem;"></textarea>
                        </div>
                    </div>

                    <div style="margin-bottom:1.25rem;">
                        <label style="display:block; font-size:0.8rem; font-weight:700; color:#0f2747; margin-bottom:0.25rem;">
                            7. Measurable Business Impact Metrics:
                        </label>
                        <textarea id="practice_art_07" class="form-control" rows="2" placeholder="Measurable human outcome: % manual time saved, precision improvement over baseline..." style="width:100%; padding:8px; border-radius:6px; border:1px solid #cbd5e1; font-size:0.8rem;"></textarea>
                    </div>

                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                        <span style="font-size:0.75rem; color:#64748b;">
                            * Once you select your project kit in the Project Bank, you can commit this specification to your official student project portfolio.
                        </span>
                        <button type="button" class="btn btn-outline btn-sm" onclick="evaluatePracticeSpec()">
                            ⚡ Evaluate Readiness Score
                        </button>
                    </div>
                </div>
            `;
        }

        html += `</div>`;
        container.innerHTML = html;

        // If active project, load existing saved spec
        if (activeProject) {
            loadStudentProjectArchSpec(activeProject.id);
        }
    })
    .catch(err => {
        container.innerHTML = `<div style="color:#dc2626; padding:1.5rem;">Error loading project context: ${err}</div>`;
    });
}

function loadStudentProjectArchSpec(projectId) {
    fetch(`/api/v1/architecture/student-projects/${projectId}/spec`, {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        if (res.status === "success" && res.data && res.data.architecture_spec) {
            const spec = res.data.architecture_spec;
            const badgeEl = document.getElementById("archSpecReadinessBadge");

            if (spec.chosen_lld_pattern) {
                const patEl = document.getElementById("spec_lld_pattern");
                if (patEl) patEl.value = spec.chosen_lld_pattern;
            }
            if (spec.artifact_01_problem_context) {
                const el = document.getElementById("spec_art_01");
                if (el) el.value = spec.artifact_01_problem_context;
            }
            if (spec.artifact_02_architecture_diagram) {
                const el = document.getElementById("spec_art_02");
                if (el) el.value = spec.artifact_02_architecture_diagram;
            }
            if (spec.artifact_03_conscious_tradeoffs) {
                const el = document.getElementById("spec_art_03");
                if (el) el.value = spec.artifact_03_conscious_tradeoffs;
            }
            if (spec.artifact_04_eval_suite) {
                const el = document.getElementById("spec_art_04");
                if (el) el.value = spec.artifact_04_eval_suite;
            }
            if (spec.artifact_05_failure_cases) {
                const el = document.getElementById("spec_art_05");
                if (el) el.value = spec.artifact_05_failure_cases;
            }
            if (spec.artifact_06_latency_cost_budget) {
                const el = document.getElementById("spec_art_06");
                if (el) el.value = spec.artifact_06_latency_cost_budget;
            }
            if (spec.artifact_07_measurable_impact) {
                const el = document.getElementById("spec_art_07");
                if (el) el.value = spec.artifact_07_measurable_impact;
            }

            if (badgeEl) {
                const pct = spec.readiness_percentage || 0;
                const isReady = spec.is_production_ready;
                badgeEl.innerHTML = `
                    <div style="display:flex; align-items:center; gap:0.5rem;">
                        <span style="font-size:0.8rem; font-weight:700; color:${isReady ? '#16a34a' : '#d97706'};">
                            Readiness: ${pct}% (${spec.passed_artifacts_count || 0}/7 Artifacts)
                        </span>
                        <span class="badge ${isReady ? 'badge-success' : 'badge-warning'}" style="font-size:0.75rem;">
                            ${isReady ? '✓ Production Verified' : 'In Progress'}
                        </span>
                    </div>
                `;
            }
        }
    })
    .catch(err => console.error("Error loading project architecture spec:", err));
}

function submitStudentArchitectureSpec(event, projectId) {
    event.preventDefault();
    const btn = document.getElementById("saveArchSpecBtn");
    if (btn) btn.disabled = true;

    const payload = {
        chosen_lld_pattern: document.getElementById("spec_lld_pattern").value,
        artifact_01_problem_context: document.getElementById("spec_art_01").value.trim(),
        artifact_02_architecture_diagram: document.getElementById("spec_art_02").value.trim(),
        artifact_03_conscious_tradeoffs: document.getElementById("spec_art_03").value.trim(),
        artifact_04_eval_suite: document.getElementById("spec_art_04").value.trim(),
        artifact_05_failure_cases: document.getElementById("spec_art_05").value.trim(),
        artifact_06_latency_cost_budget: document.getElementById("spec_art_06").value.trim(),
        artifact_07_measurable_impact: document.getElementById("spec_art_07").value.trim(),
    };

    fetch(`/api/v1/architecture/student-projects/${projectId}/spec`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify(payload)
    })
    .then(r => r.json().then(data => ({ status: r.status, body: data })))
    .then(({ status, body }) => {
        if (btn) btn.disabled = false;
        if (status === 200 && body.status === "success") {
            const d = body.data;
            alert(`✓ Architecture Specification Saved!\nReadiness Score: ${d.readiness_percentage}%\nPassed Artifacts: ${d.passed_artifacts_count}/7\nStatus: ${d.is_production_ready ? "Production Verified" : "Needs Further Detail"}`);
            loadStudentProjectArchSpec(projectId);
        } else {
            alert(`Error saving specification: ${body.detail || body.message || "Unknown error"}`);
        }
    })
    .catch(err => {
        if (btn) btn.disabled = false;
        alert(`Network error saving specification: ${err}`);
    });
}

function openLldCodeModal(patternCode) {
    fetch(`/api/v1/architecture/lld-patterns/${patternCode}`, {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        if (res.status === "success" && res.data) {
            const p = res.data;
            document.getElementById("lldModalTitle").textContent = `${p.code}: ${p.name}`;
            document.getElementById("lldModalSubtitle").innerHTML = `${escHtml(p.category)} &bull; Target SLA: ${escHtml(p.benchmarks ? Object.values(p.benchmarks).join(" | ") : "")}`;
            document.getElementById("lldModalCode").textContent = p.full_code_template || "# No template available";

            const modal = document.getElementById("lldCodeModal");
            if (modal) modal.style.display = "flex";
        }
    })
    .catch(err => alert("Error opening code template: " + err));
}

function copyLldModalCode() {
    const code = document.getElementById("lldModalCode").textContent;
    navigator.clipboard.writeText(code)
    .then(() => alert("✓ Code copied to clipboard! You can paste this directly into your Python service."))
    .catch(err => alert("Failed to copy code: " + err));
}

function loadPracticeReferenceSpec() {
    const patEl = document.getElementById("practice_lld_pattern");
    if (patEl) patEl.value = "LLD-WORKFLOW-AUTO";

    const el1 = document.getElementById("practice_art_01");
    if (el1) el1.value = "JDCOEM Examination Cell staff handling 850+ re-evaluation grievances and mark verification requests per semester, consuming 45 hours weekly of manual paper lookup.";

    const el2 = document.getElementById("practice_art_02");
    if (el2) el2.value = "Webhook Ingestion -> PII Masking -> LLM Entity Extraction -> Deterministic Pydantic Schema Rules -> SIS Database Lookup -> Deterministic Routing -> Audit Log.";

    const el3 = document.getElementById("practice_art_03");
    if (el3) el3.value = "Selected local quantized Llama-3-8B over OpenAI API to guarantee absolute student confidentiality and 0 external token cost; capped context at 2048 tokens to stay within 8GB VRAM.";

    const el4 = document.getElementById("practice_art_04");
    if (el4) el4.value = "Golden dataset of 50 historically anonymized student grievances with ground-truth department classifications. Automated pytest suite runs with target 94% accuracy threshold.";

    const el5 = document.getElementById("practice_art_05");
    if (el5) el5.value = "Handled: handwritten scan illegibility -> auto-routes to Manual Human Queue; Ambiguous course code -> triggers interactive clarification message; DB connection timeout -> returns cached receipt.";

    const el6 = document.getElementById("practice_art_06");
    if (el6) el6.value = "Input: ~800 tokens, Output: ~180 tokens. P95 latency is 1,220ms on Apple M2 Silicon. Token cost is $0.00 (self-hosted in-house server).";

    const el7 = document.getElementById("practice_art_07");
    if (el7) el7.value = "Reduces manual staff triage time by 72% (from 45 hours to 12.5 hours per week). 0 misrouted confidential examination grievances across 50-sample pilot test.";

    evaluatePracticeSpec();
}

function evaluatePracticeSpec() {
    const fields = [
        document.getElementById("practice_art_01")?.value || "",
        document.getElementById("practice_art_02")?.value || "",
        document.getElementById("practice_art_03")?.value || "",
        document.getElementById("practice_art_04")?.value || "",
        document.getElementById("practice_art_05")?.value || "",
        document.getElementById("practice_art_06")?.value || "",
        document.getElementById("practice_art_07")?.value || "",
    ];

    let passed = 0;
    fields.forEach(f => {
        const cleaned = f.trim().toLowerCase();
        if (cleaned.length >= 25 && !["lorem ipsum", "todo", "tbd", "asdf", "test test", "sample text"].some(p => cleaned.includes(p))) {
            passed += 1;
        }
    });

    const pct = Math.round((passed / 7.0) * 100);
    const isReady = pct >= 85;

    const badge = document.getElementById("archSpecPracticeBadge");
    if (badge) {
        badge.innerHTML = `
            <div style="display:flex; align-items:center; gap:0.5rem;">
                <span style="font-size:0.8rem; font-weight:700; color:${isReady ? '#16a34a' : '#d97706'};">
                    Readiness: ${pct}% (${passed}/7 Artifacts)
                </span>
                <span class="badge ${isReady ? 'badge-success' : 'badge-warning'}" style="font-size:0.75rem;">
                    ${isReady ? '✓ 100% Production Verified' : 'Draft In Progress'}
                </span>
            </div>
        `;
    }
}

// ═════════════════════════════════════════════════════════════════════════════
// v4.3 CONTROLLERS: HINT LADDER, PRE-FLIGHT, WARM-UP, GOLD WALKTHROUGH, AI-000
// ═════════════════════════════════════════════════════════════════════════════

let _hintModuleId = null;
let _hintLessonId = "lesson_1";
let _hintCurrentStep = 1;

function openHintLadderModal(moduleId, lessonId = "lesson_1") {
    _hintModuleId = moduleId;
    _hintLessonId = lessonId || "lesson_1";
    _hintCurrentStep = 1;
    showModal("hintLadderModal");
    loadHintStep(1);
}

function loadNextHintStep() {
    if (_hintCurrentStep < 3) {
        _hintCurrentStep += 1;
        loadHintStep(_hintCurrentStep);
    }
}

function loadHintStep(step) {
    const body = document.getElementById("hintLadderBody");
    const nextBtn = document.getElementById("hintNextStepBtn");
    if (!body || !_hintModuleId) return;
    body.innerHTML = "Loading 3-step hint...";
    fetch(`/api/v1/tracks/modules/${_hintModuleId}/hint-ladder`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-User-Id": currentUserId },
        body: JSON.stringify({ lesson_id: _hintLessonId || "lesson_1", step })
    })
    .then(r => r.json())
    .then(res => {
        const d = res.data || {};
        body.innerHTML = `<div class="clean-subcard" style="background:#fafbfd;"><strong>Hint Step ${d.step || step} of 3:</strong><div style="margin-top:0.4rem; line-height:1.5;">${escHtml(d.hint || '')}</div></div>`;
        if (nextBtn) nextBtn.style.display = d.next_step ? "inline-flex" : "none";
    });
}

function toggleSampleProofExample() {
    const box = document.getElementById("evSampleProofBox");
    if (!box) return;
    if (box.style.display === "block") {
        box.style.display = "none";
        return;
    }
    const mod = window._moduleCatalogMap[currentEvidenceModuleId] || {};
    const tid = mod.track_id || "trk-01";
    const tool = document.getElementById("evToolSelect")?.value || "Cursor IDE";
    const samples = {
        "trk-05": {
            url: "https://drive.google.com/file/d/1SampleShareableLink/view",
            prompt: `Act as an Indian startup financial analyst. Audit this 6-month customer ledger for churn, CAC payback, and DPDP consent gaps.`,
            bug: `The AI assumed gross margin was 90% instead of our actual 62%, which underestimated CAC payback by 3 months. I fixed the formula in cell D12.`,
            output: `Verified Sheet: CAC Rs 480, LTV Rs 3,120, LTV:CAC = 6.5x, Payback = 4.2 months.`,
            reflection: `Using Google Sheets/NotebookLM cut the first audit time from 2 hours to 20 minutes, but checking the gross margin formula manually prevented a pitch deck error.`,
        },
        "trk-06": {
            url: "https://www.figma.com/file/SampleDesignFileLink/UI-Kit",
            prompt: `Generate a 3-screen mobile event poster & booking flow with accessible contrast and clear hierarchy.`,
            bug: `AI placed light gray #94a3b8 text on white cards (2.5:1 contrast, unreadable on cheap phones). I updated body copy to #1e293b (12:1 contrast).`,
            output: `Contrast Check Passed (7.8:1 AA/AAA), exported clean SVG + PNG assets under 400KB.`,
            reflection: `AI drafts typography layouts fast, yet contrast and alignment still need careful manual checks on mobile frame widths.`,
        },
        "trk-04": {
            url: "https://colab.research.google.com/drive/1SampleEngineeringColab",
            prompt: `Write Python verification using CadQuery/FreeCAD/SciPy with explicit mm and N/mm2 SI units and boundary assertions.`,
            bug: `AI mixed cm and mm when computing beam deflection, making the factor of safety 10x too high. Converted all lengths to mm first.`,
            output: `Cantilever deflection = 0.48 mm (< 1.0 mm limit), Factor of Safety = 2.45 (PASS).`,
            reflection: `Unit consistency is the #1 bug when AI writes engineering math; locking explicit unit tests caught the 10x error before exporting.`,
        },
    };
    const s = samples[tid] || {
        url: "https://colab.research.google.com/drive/1SampleColabNotebook",
        prompt: `Use ${tool}: inspect the starter file, add input validation for negative/empty inputs, and write 3 pytest assertions without removing existing signatures.`,
        bug: `The AI kept using float() for invoice totals (causing 0.1+0.2 rounding drift) and forgot to raise ValueError for qty = -1. Replaced float with Decimal and added boundary test.`,
        output: `pytest -v -> 4 passed in 0.08s (zero warnings, Decimal('19.99') exact).`,
        reflection: `Writing failing edge-case tests first helped verify ${tool}'s patch cleanly instead of guessing if the AI code actually worked.`,
    };
    box.style.display = "block";
    box.innerHTML = `
        <strong>Example of a Good Passing Submission (${escHtml(tool)}):</strong>
        <div style="margin-top:4px; line-height:1.45;">
            <div><strong>Link:</strong> <code>${escHtml(s.url)}</code></div>
            <div><strong>Prompt:</strong> ${escHtml(s.prompt)}</div>
            <div><strong>Mistake Fixed:</strong> ${escHtml(s.bug)}</div>
            <div><strong>Result Proof:</strong> <code>${escHtml(s.output)}</code></div>
            <div><strong>Reflection:</strong> ${escHtml(s.reflection)}</div>
        </div>
    `;
}

function runLivePreFlightCheck() {
    if (!currentEvidenceModuleId) return;
    const pfBox = document.getElementById("evPreflightBox");
    if (!pfBox) return;
    pfBox.style.display = "block";
    pfBox.innerHTML = "Running live Pre-Flight Check...";
    fetch(`/api/v1/assessments/modules/${currentEvidenceModuleId}/preflight`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-User-Id": currentUserId },
        body: JSON.stringify({
            artifact_url: document.getElementById("evArtifactUrlInput").value.trim() || "https://example.com",
            reflection: document.getElementById("evReflectionInput").value.trim(),
            tool_used: document.getElementById("evToolSelect").value,
        })
    })
    .then(r => r.json())
    .then(res => {
        const d = res.data || {};
        pfBox.style.background = d.all_passed ? "#f0fdf4" : "#fffbeb";
        pfBox.style.borderColor = d.all_passed ? "#86efac" : "#fde68a";
        pfBox.innerHTML = `
            <div style="font-weight:700; margin-bottom:4px; color:${d.all_passed ? '#15803d' : '#b45309'};">Pre-Flight: ${escHtml(d.coach_label || '')}</div>
            ${(d.checks || []).map(c => `<div style="font-size:0.76rem; color:${c.passed ? '#166534' : '#991b1b'};">${c.passed ? '✓' : '✗'} ${escHtml(c.label)}</div>`).join("")}
        `;
    });
}

function completeInterviewWarmup(moduleId) {
    fetch(`/api/v1/assessments/modules/${moduleId}/warmup-complete`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-User-Id": currentUserId },
        body: JSON.stringify({ notes: "Completed 15-min No-AI Warm-Up" })
    })
    .then(r => r.json())
    .then(res => {
        alert(res.message || "15-min No-AI Warm-Up completed!");
        loadTrackJourney();
    });
}

let _goldModuleId = null;
let _goldModuleCode = null;

function openGoldWalkthroughModal(moduleId, moduleCode) {
    _goldModuleId = moduleId;
    _goldModuleCode = moduleCode;
    document.getElementById("goldModalSubtitle").textContent = `${moduleCode} · Audio + Screen Only (No Webcam) · Optional Gold Distinction`;
    renderGoldTeleprompter();
    showModal("goldWalkthroughModal");
}

function renderGoldTeleprompter() {
    const lang = document.getElementById("goldLangSelect")?.value || "en";
    const box = document.getElementById("goldTeleprompterBox");
    if (!box) return;
    const lines = {
        en: [
            `1. Problem: Here is the seeded bug/flaw in ${_goldModuleCode || 'this module'} and why it breaks production.`,
            "2. Tool Workflow: How I used the AI tool with explicit constraints (never blind copy-paste).",
            "3. Verification: The deterministic test/check I ran to prove my fix works.",
            "4. Trade-off: One limitation or edge case I would harden next."
        ],
        "hi-en": [
            `1. Problem: ${_goldModuleCode || 'Module'} mein kaunsi seeded bug/flaw thi aur woh kyun fail ho rahi thi.`,
            "2. Tool Workflow: Maine AI tool ko strict constraints ke saath kaise use kiya.",
            "3. Verification: Kaunsi test/check chala kar maine apna fix verify kiya.",
            "4. Trade-off: Ek edge-case ya improvement jo production mein aur strong kiya ja sakta hai."
        ],
        mr: [
            `1. Problem: ${_goldModuleCode || 'Module'} मधील कोणता seeded दोष होता आणि तो का तुटत होता.`,
            "2. Tool Workflow: मी AI टूल नियम आणि मर्यादांसह कसे वापरले.",
            "3. Verification: दुरुस्ती तपासण्यासाठी मी कोणती चाचणी चालवली.",
            "4. Trade-off: उत्पादनात सुधारता येणारी एक मर्यादा."
        ]
    };
    box.innerHTML = `<strong>4-Line Teleprompter (${escHtml(lang.toUpperCase())}):</strong><div style="margin-top:4px;">${(lines[lang] || lines.en).map(l => `<div>${escHtml(l)}</div>`).join("")}</div>`;
}

function submitGoldWalkthrough() {
    if (!_goldModuleId) return;
    const url = document.getElementById("goldMediaUrlInput").value.trim();
    const lang = document.getElementById("goldLangSelect").value;
    fetch(`/api/v1/assessments/modules/${_goldModuleId}/go-for-gold`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-User-Id": currentUserId },
        body: JSON.stringify({ media_url: url, language: lang })
    })
    .then(async r => {
        const res = await r.json();
        if (!r.ok) throw new Error(res.detail || "Submission failed");
        alert(res.message || "Gold Walkthrough submitted!");
        closeModal("goldWalkthroughModal");
        loadTrackJourney();
    })
    .catch(err => alert(err.message || err));
}

function openAi000OnboardingModal() {
    const body = document.getElementById("ai000ModalBody");
    if (!body) return;
    body.innerHTML = "Loading AI-000 onboarding...";
    showModal("ai000Modal");
    fetch("/api/v1/tracks/onboarding/ai-000", { headers: { "X-User-Id": currentUserId } })
    .then(r => r.json())
    .then(res => {
        const d = res.data || {};
        body.innerHTML = `
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <span class="badge ${d.completed ? 'badge-success' : 'badge-warning'}">${d.completed ? 'AI-000 Badge Earned' : 'Mandatory Pre-Sem 2 Onboarding'}</span>
                ${d.quiz_score_last !== null && d.quiz_score_last !== undefined ? `<span style="font-size:0.78rem;">Last Score: <strong>${d.quiz_score_last}%</strong></span>` : ''}
            </div>
            <div style="display:flex; flex-direction:column; gap:0.55rem;">
                ${(d.lessons || []).map((l, idx) => `
                    <details class="clean-subcard" style="background:#ffffff; font-size:0.8rem;" ${idx === 0 ? 'open' : ''}>
                        <summary style="cursor:pointer; font-weight:700; color:#0f172a;">${escHtml(l.title)}</summary>
                        <div style="margin-top:0.5rem; display:flex; flex-direction:column; gap:0.45rem; font-size:0.78rem; color:#334155; line-height:1.5;">
                            ${l.plain_summary ? `<div>${escHtml(l.plain_summary)}</div>` : ''}
                            ${l.analogy ? `<div style="background:#eff6ff; color:#1e40af; padding:0.4rem 0.6rem; border-radius:6px;">${escHtml(l.analogy)}</div>` : ''}
                            ${l.try_it_prompt ? `
                                <div>
                                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:3px;">
                                        <strong style="font-size:0.74rem; color:#0f172a;">Try / Read Example:</strong>
                                        <button type="button" class="btn btn-outline btn-sm" data-prompt-raw="${escHtml(l.try_it_prompt)}" onclick="copyPromptFromButton(this)">Copy</button>
                                    </div>
                                    <pre style="background:#0f172a; color:#e2e8f0; padding:0.45rem 0.6rem; border-radius:6px; font-size:0.72rem; white-space:pre-wrap; margin:0; font-family:monospace;">${escHtml(l.try_it_prompt)}</pre>
                                </div>
                            ` : ''}
                            ${Array.isArray(l.key_takeaways) && l.key_takeaways.length ? `<ul style="margin:0; padding-left:1.1rem;">${l.key_takeaways.map(k => `<li>${escHtml(k)}</li>`).join("")}</ul>` : ''}
                            ${l.video_url ? `<div><a href="${escHtml(l.video_url)}" target="_blank" rel="noopener" class="btn btn-outline btn-sm">${escHtml(l.video_title || 'Watch Short Guide ↗')}</a></div>` : ''}
                        </div>
                    </details>
                `).join("")}
            </div>
            <div class="clean-subcard" style="background:#f8fafc; font-size:0.78rem;">
                <strong>EvidenceVault Privacy Notice &amp; Integrity Pledge:</strong> Prompt logs &amp; optional walkthroughs are retained for Sem End + 6m with zero AI model training use (DPDP aligned).
                <div style="margin-top:0.5rem; display:flex; gap:0.5rem; flex-wrap:wrap;">
                    <button class="btn btn-outline btn-sm" onclick="submitAi000Pledge()">1. Accept Privacy Notice &amp; Integrity Pledge</button>
                    <button class="btn btn-primary btn-sm" onclick="closeModal('ai000Modal'); openCompetencyQuiz('mod-onboard-00', 'AI-000', 'AI Literacy & Data Privacy Hygiene')">2. Take AI-000 Quiz (&ge;90%)</button>
                </div>
            </div>
        `;
    });
}

function submitAi000Pledge() {
    fetch("/api/v1/tracks/onboarding/ai-000/pledge", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-User-Id": currentUserId },
        body: JSON.stringify({ privacy_notice_accepted: true, integrity_pledge_accepted: true, preferred_language: "en" })
    })
    .then(r => r.json())
    .then(res => {
        alert(res.message || "Pledge accepted!");
        openAi000OnboardingModal();
    });
}




let _activeLessonQuizState = { moduleId: null, lessonId: null, questions: [] };

function openLessonQuizModal(moduleId, lessonId, lessonTitle) {
    const modal = document.getElementById("lessonQuizModal");
    const body = document.getElementById("lqModalBody");
    const submitBtn = document.getElementById("lqSubmitBtn");
    if (!modal || !body) return;

    _activeLessonQuizState = { moduleId, lessonId, lessonTitle: lessonTitle || lessonId, questions: [] };
    document.getElementById("lqModalTitle").textContent = `20-Marks Practical Test — ${lessonTitle || lessonId}`;
    document.getElementById("lqModalSubtitle").textContent = "5 Questions × 4 Marks = 20 Marks · Score ≥16/20 (80%) to pass · Unlimited retries";
    body.innerHTML = `<p style="color:#64748b;">Loading 20-Marks Practical Test...</p>`;
    if (submitBtn) {
        submitBtn.style.display = "inline-flex";
        submitBtn.disabled = true;
    }
    modal.style.display = "flex";

    fetch(`/api/v1/tracks/modules/${moduleId}/lessons/${lessonId}/quiz`, {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        const d = res.data;
        if (!d || !Array.isArray(d.questions)) {
            body.innerHTML = `<p style="color:#dc2626;">Could not load practical test.</p>`;
            return;
        }
        _activeLessonQuizState.questions = d.questions;
        if (submitBtn) submitBtn.disabled = false;
        const totMarks = d.total_marks || (d.questions.length * 4);
        const passMarks = d.passing_marks || Math.round(totMarks * 0.8);
        document.getElementById("lqModalSubtitle").textContent = `${d.questions.length} Questions × ${d.marks_per_question || 4} Marks = ${totMarks} Marks · Score ≥${passMarks}/${totMarks} (80%) to pass · Unlimited retries`;

        const prevBestMarks = d.previous_result ? (d.previous_result.best_marks ?? Math.round(((d.previous_result.score_percent || 0) * totMarks) / 100)) : 0;
        const prevBanner = d.previous_result ? `
            <div style="background:${d.previous_result.passed ? '#f0fdf4' : '#fef3c7'}; border:1px solid ${d.previous_result.passed ? '#bbf7d0' : '#fde68a'}; border-radius:8px; padding:0.55rem 0.8rem; font-size:0.79rem; color:#0f172a;">
                <strong>Previous Best:</strong> ${prevBestMarks}/${totMarks} Marks (${d.previous_result.score_percent}% · ${d.previous_result.attempts} attempt${d.previous_result.attempts === 1 ? '' : 's'}) — ${d.previous_result.passed ? 'Passed ✓' : `Keep trying to score ≥${passMarks}/${totMarks}`}
            </div>
        ` : '';

        body.innerHTML = prevBanner + d.questions.map((q, idx) => `
            <div class="clean-subcard" style="background:#fafbfd;">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:0.4rem; margin-bottom:0.45rem;">
                    <div style="font-weight:700; color:#0f172a;">Q${idx + 1}. ${escHtml(q.question)}</div>
                    <span class="badge badge-info" style="flex-shrink:0; font-size:0.68rem;">${d.marks_per_question || 4} Marks</span>
                </div>
                <div style="display:flex; flex-direction:column; gap:0.35rem;">
                    ${q.options.map((opt) => `
                        <label style="display:flex; align-items:flex-start; gap:0.5rem; cursor:pointer; font-size:0.81rem; color:#334155; padding:0.35rem 0.5rem; border-radius:6px; border:1px solid #e2e8f0; background:#ffffff;">
                            <input type="radio" name="lq_${escHtml(q.id)}" value="${escHtml(opt)}" style="margin-top:3px; accent-color:var(--primary-color);">
                            <span>${escHtml(opt)}</span>
                        </label>
                    `).join("")}
                </div>
            </div>
        `).join("");
    })
    .catch(() => {
        body.innerHTML = `<p style="color:#dc2626;">Failed to load practical test.</p>`;
    });
}

function submitLessonQuiz() {
    const { moduleId, lessonId, lessonTitle, questions } = _activeLessonQuizState;
    if (!moduleId || !lessonId || !questions.length) return;
    const answers = {};
    for (const q of questions) {
        const checked = document.querySelector(`input[name="lq_${CSS.escape(q.id)}"]:checked`);
        if (!checked) {
            alert(`Please answer all ${questions.length} questions before submitting.`);
            return;
        }
        answers[q.id] = checked.value;
    }

    const submitBtn = document.getElementById("lqSubmitBtn");
    if (submitBtn) submitBtn.disabled = true;

    fetch(`/api/v1/tracks/modules/${moduleId}/lessons/${lessonId}/quiz-submit`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-User-Id": currentUserId },
        body: JSON.stringify({ answers })
    })
    .then(r => r.json())
    .then(res => {
        const d = res.data;
        const body = document.getElementById("lqModalBody");
        if (!d || !body) return;
        if (submitBtn) submitBtn.style.display = "none";

        const earned = d.earned_marks ?? (d.correct_count * 4);
        const totMarks = d.total_marks ?? (d.total * 4);
        const passMarks = d.passing_marks ?? Math.round(totMarks * 0.8);

        body.innerHTML = `
            <div style="background:${d.passed ? '#f0fdf4' : '#fef2f2'}; border:1px solid ${d.passed ? '#86efac' : '#fecaca'}; border-radius:8px; padding:0.85rem 1rem; color:${d.passed ? '#166534' : '#991b1b'};">
                <div style="font-weight:700; font-size:0.98rem;">
                    ${d.passed ? '20-Marks Practical Test Passed!' : `Keep Practicing — Score ≥${passMarks}/${totMarks} Required`} (${earned}/${totMarks} Marks · ${d.correct_count}/${d.total} · ${d.score_percent}%)
                </div>
                <div style="font-size:0.79rem; margin-top:3px;">
                    ${d.passed ? 'This practical checkpoint is now marked complete.' : 'Review the explanations below and click Retake when ready.'}
                </div>
                ${!d.passed ? `<button type="button" class="btn btn-primary btn-sm" style="margin-top:0.55rem;" onclick="openLessonQuizModal('${moduleId}', '${escHtml(lessonId)}', '${escHtml(lessonTitle || '')}')">Retake 20-Marks Test</button>` : ''}
            </div>
            ${(d.results || []).map((r, idx) => `
                <div class="clean-subcard" style="border-left:3px solid ${r.is_correct ? '#16a34a' : '#dc2626'}; background:#fafbfd;">
                    <div style="font-weight:700; color:#0f172a; margin-bottom:0.3rem;">Q${idx + 1}. ${escHtml(r.question)} <span style="font-weight:600; font-size:0.74rem; color:${r.is_correct ? '#16a34a' : '#dc2626'};">(${r.is_correct ? '4/4' : '0/4'} Marks)</span></div>
                    <div style="font-size:0.78rem; color:${r.is_correct ? '#166534' : '#991b1b'};">
                        <strong>Your Answer:</strong> ${escHtml(r.selected_answer)} ${r.is_correct ? '✓' : '✗'}
                    </div>
                    ${!r.is_correct ? `<div style="font-size:0.78rem; color:#166534; margin-top:2px;"><strong>Correct Answer:</strong> ${escHtml(r.correct_answer)}</div>` : ''}
                    <div style="font-size:0.77rem; color:#475569; margin-top:4px;"><strong>Explanation:</strong> ${escHtml(r.explanation || '')}</div>
                </div>
            `).join("")}
        `;
        if (typeof loadTrackJourney === "function" && document.getElementById("view-track-journey")?.classList.contains("active")) {
            loadTrackJourney();
        } else if (document.getElementById("view-tracks")?.classList.contains("active")) {
            loadTracks();
        }
    })
    .catch(() => {
        if (submitBtn) submitBtn.disabled = false;
        alert("Failed to submit practical test.");
    });
}
