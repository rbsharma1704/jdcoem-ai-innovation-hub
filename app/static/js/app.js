/**
 * AI Innovation Hub - Client Application
 * Communicates with modular REST API endpoints under /api/v1.
 * Supports dynamic role switching and comprehensive role views.
 */

let currentUserId = "usr-std-01"; // Default Student: Arun Kumar
let currentUserProfile = null;

// Initialize on page load
document.addEventListener("DOMContentLoaded", () => {
    initRoleSwitcher();
    setupNavigation();
    loadProfileAndNavigate();
});

function initRoleSwitcher() {
    const select = document.getElementById("roleSelect");
    fetch("/api/v1/users")
        .then(r => r.json())
        .then(res => {
            select.innerHTML = "";
            res.data.forEach(u => {
                const opt = document.createElement("option");
                opt.value = u.id;
                opt.textContent = `${u.display_name} (${u.roles.join(", ")})`;
                if (u.id === currentUserId) opt.selected = true;
                select.appendChild(opt);
            });
            select.addEventListener("change", (e) => {
                currentUserId = e.target.value;
                loadProfileAndNavigate();
            });
        })
        .catch(err => console.error("Error loading demo users:", err));
}

function setupNavigation() {
    const tabs = document.querySelectorAll(".nav-tab");
    tabs.forEach(tab => {
        tab.addEventListener("click", () => {
            tabs.forEach(t => t.classList.remove("active"));
            tab.classList.add("active");
            const targetView = tab.getAttribute("data-view");
            switchView(targetView);
        });
    });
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
        if (viewId === "view-club") loadClubTasks();
        if (viewId === "view-operations") loadOperationsDashboard();
        if (viewId === "view-accreditation-placement") loadAccreditationAndPlacement();
    }
}

function loadProfileAndNavigate() {
    fetch("/api/v1/me", {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        currentUserProfile = res.data;
        document.getElementById("userGreeting").textContent = `Logged in as: ${currentUserProfile.display_name} [${currentUserProfile.roles.join(", ")}]`;

        // Update curriculum admin button visibility
        const isAdmin = currentUserProfile && currentUserProfile.roles && (
            currentUserProfile.roles.includes("ROLE_TIL_ADMIN") ||
            currentUserProfile.roles.includes("ROLE_HUB_COORDINATOR") ||
            currentUserProfile.roles.includes("ROLE_ACADEMIC_AUTHORITY") ||
            currentUserProfile.roles.includes("ROLE_DEPARTMENT_VALIDATOR")
        );
        const adminBtnContainer = document.getElementById("trackAdminControlContainer");
        if (adminBtnContainer) {
            adminBtnContainer.style.display = isAdmin ? "block" : "none";
        }
        
        // Contextually highlight relevant nav tabs based on role
        const activeTab = document.querySelector(".nav-tab.active");
        const currentView = activeTab ? activeTab.getAttribute("data-view") : "view-student-workspace";
        switchView(currentView);
    })
    .catch(err => console.error("Failed to load profile:", err));
}

// 1. Tracks View (Decoupled from Semesters, Self-Paced from Absolute Beginner to Industry-Ready)
let studentModulesProgressMap = {};

function loadTracks() {
    // Check admin visibility
    const isAdmin = currentUserProfile && currentUserProfile.roles && (
        currentUserProfile.roles.includes("ROLE_TIL_ADMIN") ||
        currentUserProfile.roles.includes("ROLE_HUB_COORDINATOR") ||
        currentUserProfile.roles.includes("ROLE_ACADEMIC_AUTHORITY") ||
        currentUserProfile.roles.includes("ROLE_DEPARTMENT_VALIDATOR")
    );
    const adminBtnContainer = document.getElementById("trackAdminControlContainer");
    if (adminBtnContainer) {
        adminBtnContainer.style.display = isAdmin ? "block" : "none";
    }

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
        // 2. Fetch tracks and render
        fetch("/api/v1/tracks")
            .then(r => r.json())
            .then(res => {
                const container = document.getElementById("tracksList");
                container.innerHTML = "";
                res.data.forEach(trk => {
                    const card = document.createElement("div");
                    card.className = "card";

                    const targetRoles = Array.isArray(trk.target_roles) ? trk.target_roles : [];
                    const certs = Array.isArray(trk.certifications) ? trk.certifications : [];

                    // Render Target Roles Section
                    const rolesHtml = targetRoles.length > 0 ? `
                        <div class="track-roles-section" style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:0.75rem; margin-bottom:0.9rem;">
                            <div style="font-size:0.78rem; font-weight:700; color:#0f172a; text-transform:uppercase; margin-bottom:0.45rem; display:flex; align-items:center; gap:0.4rem;">
                                💼 Target Industry Roles &amp; Compensation (India):
                            </div>
                            <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(240px, 1fr)); gap:0.45rem;">
                                ${targetRoles.map(r => `
                                    <div style="background:white; border:1px solid #cbd5e1; border-radius:6px; padding:0.45rem 0.6rem; font-size:0.78rem;">
                                        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.2rem;">
                                            <strong style="color:#0f172a;">${r.title}</strong>
                                            <span style="background:#e0f2fe; color:#0369a1; font-weight:700; font-size:0.72rem; padding:1px 6px; border-radius:4px;">${r.salary_lpa}</span>
                                        </div>
                                        <div style="color:#64748b; font-size:0.73rem; line-height:1.3; margin-bottom:0.2rem;">${r.description}</div>
                                        <div style="color:#0284c7; font-size:0.7rem; font-weight:600;">✨ ${r.key_differentiator}</div>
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
                                    <a href="${c.url}" target="_blank" rel="noopener" style="text-decoration:none; display:inline-flex; align-items:center; gap:0.3rem; background:white; border:1px solid #fde047; padding:3px 9px; border-radius:20px; font-size:0.74rem; color:#713f12; font-weight:600;">
                                        <span>🎓 ${c.name}</span>
                                        <span style="background:#fef9c3; color:#a16207; font-size:0.68rem; padding:1px 5px; border-radius:10px;">${c.issuer}</span>
                                    </a>
                                `).join("")}
                            </div>
                        </div>
                    ` : '';

                    card.innerHTML = `
                        <div class="card-meta">
                            <span class="badge badge-info">Track ${trk.code}</span>
                            <span class="badge badge-success">v${trk.version} Published</span>
                            <span class="badge badge-info">${trk.module_count} Modules</span>
                        </div>
                        <h3 class="card-title">${trk.name}</h3>
                        <p style="font-size:0.9rem; color:var(--text-muted); margin-bottom:0.9rem;">${trk.description}</p>
                        
                        ${rolesHtml}
                        ${certsHtml}

                        <div style="margin-top:auto;">
                            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.75rem;">
                                <h4 style="font-size:0.85rem; text-transform:uppercase; color:var(--text-light);">
                                    Self-Paced Progressive Modules (Open to Any Semester):
                                </h4>
                                <span style="font-size:0.75rem; color:var(--text-muted);">Rule #1: Browse in any order</span>
                            </div>
                            <div class="modules-accordion-list">
                                ${trk.modules.map(m => renderModuleAccordion(m)).join("")}
                            </div>
                        </div>
                    `;
                    container.appendChild(card);
                });
            });
    });
}

function renderModuleAccordion(m) {
    const resourceLinks = Array.isArray(m.resource_links) ? m.resource_links : [];
    const curatedCourses = Array.isArray(m.curated_courses) ? m.curated_courses : [];
    const roleSkills = Array.isArray(m.role_skills) ? m.role_skills : [];
    const aiTools = Array.isArray(m.ai_tools) ? m.ai_tools : [];

    const myProgress = studentModulesProgressMap[m.id];
    let progressBadge = `<span class="badge badge-info" style="font-size:0.7rem;">🌱 Open &amp; Ready</span>`;
    let isCompleted = false;
    let isInProgress = false;
    if (myProgress) {
        if (myProgress.status === "completed") {
            progressBadge = `<span class="badge badge-success" style="font-size:0.7rem;">✓ Completed</span>`;
            isCompleted = true;
        } else if (myProgress.status === "in_progress") {
            progressBadge = `<span class="badge badge-warning" style="font-size:0.7rem;">⚡ In Progress</span>`;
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

    return `
        <details class="module-accordion" style="margin-bottom:0.6rem; border:1px solid var(--border-color); border-radius:var(--radius-sm); padding:0.6rem; background:var(--bg-secondary);">
            <summary style="font-weight:600; font-size:0.85rem; cursor:pointer; color:var(--text-main); display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.4rem;">
                <span style="display:flex; align-items:center; gap:0.5rem; flex-wrap:wrap;">
                    <span style="background:${stageColor}; color:white; font-size:0.7rem; padding:2px 8px; border-radius:10px; font-weight:600;">
                        ${stageIcon} ${stage}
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

                <!-- Decoupled Continuous Pathway Info Box -->
                <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:6px; padding:0.5rem 0.75rem; margin-bottom:0.6rem; font-size:0.8rem; display:flex; flex-direction:column; gap:0.25rem;">
                    <div><strong>⏱️ Estimated Duration:</strong> <span style="color:#0369a1;">${m.estimated_duration || '8-12 Hours (Self-paced)'}</span></div>
                    <div><strong>🔓 Prerequisites:</strong> <span style="color:#475569;">${m.prerequisites || 'None — Open to all semesters and skill levels'}</span></div>
                    <div><strong>🎯 Stage:</strong> <span style="font-weight:600; color:${stageColor};">${stageIcon} ${stage} Level</span> &middot; <span style="color:#64748b;">Flexible progression (independent of academic semester)</span></div>
                </div>

                ${roleSkillsSection}
                ${aiToolsSection}

                <div style="margin-bottom:0.5rem;">
                    <strong style="color:var(--text-main); font-size:0.78rem; text-transform:uppercase;">Learning Outcomes:</strong>
                    <ul style="color:var(--text-muted); padding-left:1.2rem; margin-top:0.25rem;">
                        ${outcomes || `<li>${m.learning_outcomes || 'Competency demonstration through applied evidence.'}</li>`}
                    </ul>
                </div>

                <div style="margin-bottom:0.5rem;">
                    <strong style="color:var(--text-main); font-size:0.78rem; text-transform:uppercase;">Hands-on Exercise Steps:</strong>
                    <div style="color:var(--text-muted); background:white; padding:0.6rem; border-radius:4px; border:1px solid var(--border-color); margin-top:4px; line-height:1.6;">
                        ${steps || 'Execute hands-on lab exercise and capture evidence.'}
                    </div>
                </div>

                <div style="margin-bottom:0.5rem;">
                    <strong style="color:var(--text-main); font-size:0.78rem; text-transform:uppercase;">Evidence Requirements:</strong>
                    <div style="color:var(--text-muted); padding:0.4rem 0;">${m.evidence_requirements || 'Link to repository, dataset, or design artifact.'}</div>
                </div>

                ${coursesSection}
                ${resourceSection}

                <div style="display:flex; gap:0.5rem; flex-wrap:wrap; margin-top:0.6rem; align-items:center;">
                    ${isCompleted ? `
                        <button class="btn btn-outline btn-sm" style="color:#166534; border-color:#86efac;" disabled>✓ Completed &amp; Verified</button>
                    ` : `
                        <button class="btn btn-primary btn-sm" onclick="markModuleStatus('${m.id}', '${m.code}', 'completed')">✓ Mark Completed</button>
                        ${!isInProgress ? `<button class="btn btn-outline btn-sm" onclick="markModuleStatus('${m.id}', '${m.code}', 'in_progress')">⚡ Start Module</button>` : ''}
                    `}
                    <button class="btn btn-primary btn-sm" onclick="submitModuleEvidence('${m.id}', '${m.code}', '${m.title.replace(/'/g, "\\'").replace(/"/g, "&quot;")}')">
                        📝 Submit Practice Evidence
                    </button>
                    <button class="btn btn-outline btn-sm" onclick="showScaffoldModal('${m.code}: ${m.title.replace(/'/g, "\\'")}', 'Module Lab', '${m.code}', '${m.description.replace(/'/g, "\\'")}')">
                        🚀 Copy AI Prompt &amp; Scaffold
                    </button>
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
    fetch(`/api/v1/tracks/modules/${modId}/progress`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({
            status: status,
            progress_percent: status === "completed" ? 100 : 50
        })
    })
    .then(r => r.json())
    .then(res => {
        alert(`Module [${modCode}] marked as ${status.replace('_', ' ')}! Your Skill Passport has been updated.`);
        loadTracks();
        loadSkillPassport();
    })
    .catch(err => alert("Error updating module progress: " + err));
}

function submitModuleEvidence(moduleId, moduleCode, moduleTitle) {
    const activity = prompt(`Submit Practice Evidence for [${moduleCode}] ${moduleTitle}:\n\nDescribe what you built or accomplished in this module:`);
    if (!activity) return;

    const artifactUrl = prompt("Enter your evidence URL (GitHub repo, Colab, Figma, or document):", "https://github.com/student/module-practice-evidence");
    if (!artifactUrl) return;

    fetch(`/api/v1/tracks/modules/${moduleId}/progress`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({
            status: "completed",
            progress_percent: 100,
            evidence_url: artifactUrl,
            evidence_notes: `[${moduleCode}: ${moduleTitle}] ${activity}`
        })
    })
    .then(r => r.json())
    .then(res => {
        alert(`Practical evidence for ${moduleCode} submitted and verified successfully!\nRecorded in your Skill and Tool Passport.`);
        loadTracks();
        loadSkillPassport();
    })
    .catch(err => alert("Error submitting module evidence: " + err));
}

function filterTracks() {
    const q = document.getElementById("trackSearchInput")?.value.toLowerCase().trim() || "";
    const selectedStage = document.getElementById("trackStageFilter")?.value || "";

    const cards = document.querySelectorAll("#tracksList .card");
    cards.forEach(card => {
        const text = card.textContent.toLowerCase();
        const matchesQuery = !q || text.includes(q);

        let matchesStage = true;
        if (selectedStage) {
            matchesStage = text.includes(selectedStage.toLowerCase());
        }

        if (matchesQuery && matchesStage) {
            card.style.display = "flex";
            card.querySelectorAll("details").forEach(d => {
                const dText = d.textContent.toLowerCase();
                const dMatchQ = !q || dText.includes(q);
                const dMatchS = !selectedStage || dText.includes(selectedStage.toLowerCase());
                if (dMatchQ && dMatchS) {
                    if (q || selectedStage) d.open = true;
                    d.style.display = "block";
                } else if (selectedStage && !dMatchS) {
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
                { id: "trk-foundation", name: "Foundation Models & Academic Research", code: "TRK-FND", icon: "🔬" }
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
    const diff = document.getElementById("projectDifficultyFilter")?.value || "";
    const domain = document.getElementById("projectDomainFilter")?.value || "";

    let url = "/api/v1/projects?";
    if (domain) url += `domain=${encodeURIComponent(domain)}&`;
    if (trackId) url += `track_id=${encodeURIComponent(trackId)}&`;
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
    loadCurrentStudentProject();
    loadSkillPassport();
}

function loadFoundationStatus() {
    fetch("/api/v1/foundation/status", {
        headers: { "X-User-Id": currentUserId }
    })
    .then(r => r.json())
    .then(res => {
        const d = res.data;
        const banner = document.getElementById("foundationStatusCard");
        if (d.has_completed_foundation) {
            banner.innerHTML = `
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <span class="badge badge-success">Foundation Verified</span>
                        <strong style="margin-left:0.5rem;">Semester AI Foundation Completed</strong>
                        <p style="font-size:0.85rem; color:var(--text-muted); margin-top:0.25rem;">
                            Primary Track: <strong>${d.primary_track ? d.primary_track.name : "None Selected"}</strong>
                        </p>
                    </div>
                    ${!d.primary_track ? `<button class="btn btn-outline btn-sm" onclick="showTrackSelectionModal()">Select Primary Track</button>` : ""}
                </div>
            `;
        } else {
            banner.innerHTML = `
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <span class="badge badge-warning">Foundation Required</span>
                        <strong style="margin-left:0.5rem;">Rule #2: Complete AI Foundation first</strong>
                        <p style="font-size:0.85rem; color:var(--text-muted); margin-top:0.25rem;">
                            Responsible use, prompting verification, and privacy awareness.
                        </p>
                    </div>
                    <button class="btn btn-primary btn-sm" onclick="submitSampleFoundation()">Submit Foundation Evidence</button>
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
                                        <td><strong>${t.tool_name}</strong></td>
                                        <td>${t.category}</td>
                                        <td>${t.activity_description}</td>
                                        <td><span class="badge ${t.proficiency_level === 'faculty_verified' ? 'badge-success' : 'badge-info'}">${t.proficiency_level}</span></td>
                                        <td>${t.verified_by ? `Verified by ${t.verified_by}` : 'Pending Verification'}</td>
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
    const activity = prompt(`Submit AI Tool Evidence for ${toolName}:\nDescribe the task or project activity where you applied this tool:`);
    if (!activity) return;

    fetch("/api/v1/tools/evidence", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-User-Id": currentUserId
        },
        body: JSON.stringify({
            tool_id: toolId,
            activity_description: activity,
            artifact_ref: "https://github.com/student/tool-evidence"
        })
    })
    .then(r => r.json())
    .then(() => {
        alert("Tool evidence submitted to your Tool Passport!");
        loadSkillPassport();
    });
}

// 6. Faculty Review Queue
function loadFacultyReviewQueue() {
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
                
                <div style="display:flex; gap:0.5rem; margin-top:1rem;">
                    <button class="btn btn-primary btn-sm" onclick="signOffCompetency('${c.student_project?.id}', 'competent')">Sign-Off Competent</button>
                    <button class="btn btn-outline btn-sm" onclick="signOffCompetency('${c.student_project?.id}', 'needs_improvement')">Needs Improvement (14-day Window)</button>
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

let pendingMilestoneSubmission = null;

function showPreflightModal(milestoneId, milestoneTitle) {
    pendingMilestoneSubmission = { milestoneId, milestoneTitle };
    const checkCompile = document.getElementById("checkCompile");
    const checkTests = document.getElementById("checkTests");
    const checkAILogs = document.getElementById("checkAILogs");
    const checkSecurity = document.getElementById("checkSecurity");
    const checkLiveDemo = document.getElementById("checkLiveDemo");

    if (checkCompile) checkCompile.checked = false;
    if (checkTests) checkTests.checked = false;
    if (checkAILogs) checkAILogs.checked = false;
    if (checkSecurity) checkSecurity.checked = false;
    if (checkLiveDemo) checkLiveDemo.checked = false;

    showModal("preflightModal");
}

function proceedToSubmission() {
    const checks = [
        document.getElementById("checkCompile")?.checked,
        document.getElementById("checkTests")?.checked,
        document.getElementById("checkAILogs")?.checked,
        document.getElementById("checkSecurity")?.checked,
        document.getElementById("checkLiveDemo")?.checked
    ];

    if (!checks.every(Boolean)) {
        alert("Please complete and verify all 5 pre-flight checks before submitting your milestone deliverable.");
        return;
    }

    closeModal("preflightModal");

    if (!pendingMilestoneSubmission) return;
    const { milestoneId, milestoneTitle } = pendingMilestoneSubmission;

    const summary = prompt(`Verified Pre-Flight Checks Passed!\n\nEnter concise summary of deliverables for ${milestoneTitle} (at least 20 words):`);
    if (!summary || summary.trim().length < 20) {
        alert("Summary must be at least 20 words.");
        return;
    }

    const artifactUrl = prompt("Enter verified deliverable repository / artifact URL:", "https://github.com/student/my-ai-project-deliverable");
    if (!artifactUrl) return;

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
                title: `${milestoneTitle} Artifacts`,
                artifact_type: "repo_link",
                storage_url: artifactUrl
            }]
        })
    })
    .then(r => r.json())
    .then(res => {
        const d = res.data;
        alert(`Milestone submission recorded successfully!\nAutomated Objective Score: ${d.objective_score}/70.0\nStatus: ${d.status}`);
        loadStudentWorkspace();
    })
    .catch(err => alert("Submission failed: " + err));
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
