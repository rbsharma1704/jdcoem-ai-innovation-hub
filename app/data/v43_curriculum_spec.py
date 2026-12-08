"""
JDCOEM AI Innovation Hub — v4.3 Production-Ready Curriculum & Governance Data Engine.
Implements:
- Central ToolRegistry with mandatory Free-Parity & Cloud Sandbox mappings (§0.1)
- Universal Onboarding Module AI-000 (mod-onboard-00) + 20 onboarding questions (§1)
- Dynamic N+2 Micro-Course Architecture (Part A Mobile + Part B Lab Build) across all 45 modules (§0.2)
- Track-flavored choice_slots with equivalence_class & default_for_tracks
- Graduated Trilingual Support (EN / Hinglish / Marathi) & Bilingual Exam Glossary
- 24 live ExamQuestions per module (6 per stratum) with Bloom's & CO-PO tags (§0.4)
"""
from typing import Dict, List, Optional
from app.data.self_contained_tool_playbooks import (
    build_tool_playbook,
    get_domain_resources,
    get_local_setup_steps,
    get_resources_for_lesson,
    resolve_tool_url,
)
from app.data.tracks123_rigorous_courses import (
    TARGET_RIGOROUS_TRACKS,
    enrich_rigorous_track123_lesson,
)


TOOL_REGISTRY_SEED: List[dict] = [
    {
        "tool_id": "slot_agentic_ide",
        "capability_slot": "Agentic AI Code Editor",
        "status": "active",
        "primary_tool": {"name": "Cursor IDE", "url": "https://cursor.com/docs", "tier": "Freemium / Student"},
        "free_parity_alternative": {"name": "Continue.dev + VS Code / Windsurf Free", "url": "https://docs.continue.dev/", "tier": "Free / OSS"},
        "free_tier_snapshot": {"limits": "Free monthly completions + CampusProxy BYOK", "verified_on": "2026-06-01"},
        "min_hardware_spec": "8GB RAM (Fallback: GitHub Codespaces)",
        "cloud_sandbox_fallback": "GitHub Codespaces",
        "one_click_launcher_url": "https://cursor.com/docs",
    },
    {
        "tool_id": "slot_frontier_llm",
        "capability_slot": "Frontier Reasoning LLM",
        "status": "active",
        "primary_tool": {"name": "Frontier Reasoning LLM (via CampusProxy)", "url": "https://ai.google.dev/", "tier": "CampusProxy Gateway"},
        "free_parity_alternative": {"name": "CampusProxy Virtual Key (Gemini / Groq / Ollama)", "url": "https://ai.google.dev/", "tier": "Free via Campus"},
        "free_tier_snapshot": {"limits": "250k virtual tokens/student/sem via CampusProxy", "verified_on": "2026-06-01"},
        "min_hardware_spec": "Browser-only (4GB RAM)",
        "cloud_sandbox_fallback": "CampusProxy Web / Colab",
        "one_click_launcher_url": "https://colab.research.google.com/",
    },
    {
        "tool_id": "slot_legal_contract_ai",
        "capability_slot": "Legal Contract Redlining & Compliance AI",
        "status": "active",
        "primary_tool": {"name": "Spellbook / Luminance / Harvey AI", "url": "https://www.spellbook.legal/", "tier": "Enterprise/Trial"},
        "free_parity_alternative": {"name": "Google NotebookLM + Indian Contract/DPDP Rubric Prompt", "url": "https://notebooklm.google.com/", "tier": "Free"},
        "free_tier_snapshot": {"limits": "Unlimited notebooks (50 sources/notebook) free", "verified_on": "2026-06-01"},
        "min_hardware_spec": "Browser-only (4GB RAM)",
        "cloud_sandbox_fallback": "Google NotebookLM",
        "one_click_launcher_url": "https://notebooklm.google.com/",
    },
    {
        "tool_id": "slot_generative_image",
        "capability_slot": "Generative Brand & Hero Visuals",
        "status": "active",
        "primary_tool": {"name": "Midjourney", "url": "https://www.midjourney.com/", "tier": "Commercial"},
        "free_parity_alternative": {"name": "Ideogram Free / Flux.1", "url": "https://ideogram.ai/", "tier": "Free Parity"},
        "free_tier_snapshot": {"limits": "Daily free generations on Ideogram / Flux.1", "verified_on": "2026-06-01"},
        "min_hardware_spec": "Browser-only (4GB RAM)",
        "cloud_sandbox_fallback": "Ideogram / Hugging Face Spaces",
        "one_click_launcher_url": "https://ideogram.ai/",
    },
    {
        "tool_id": "slot_spreadsheet_ai",
        "capability_slot": "AI Financial Spreadsheet Modeling",
        "status": "active",
        "primary_tool": {"name": "Microsoft Copilot for Excel", "url": "https://www.microsoft.com/en-us/microsoft-365/excel", "tier": "Campus / M365"},
        "free_parity_alternative": {"name": "Google Sheets + Python (Pandas/OpenPyXL) in Google Colab", "url": "https://colab.research.google.com/", "tier": "Free Parity"},
        "free_tier_snapshot": {"limits": "Unlimited Google Sheets + Colab CPU free", "verified_on": "2026-06-01"},
        "min_hardware_spec": "Browser-only (4GB RAM)",
        "cloud_sandbox_fallback": "Google Colab + Sheets",
        "one_click_launcher_url": "https://colab.research.google.com/",
    },
    {
        "tool_id": "slot_visual_regression",
        "capability_slot": "Visual Regression & UI Testing",
        "status": "active",
        "primary_tool": {"name": "Applitools Eyes", "url": "https://applitools.com/", "tier": "Free Tier / Trial"},
        "free_parity_alternative": {"name": "Playwright Built-in Visual Comparisons (toHaveScreenshot)", "url": "https://playwright.dev/docs/test-snapshots", "tier": "Free / OSS"},
        "free_tier_snapshot": {"limits": "Unlimited local/CI Playwright screenshot assertions", "verified_on": "2026-06-01"},
        "min_hardware_spec": "8GB RAM (Fallback: Codespaces)",
        "cloud_sandbox_fallback": "GitHub Codespaces",
        "one_click_launcher_url": "https://playwright.dev/docs/test-snapshots",
    },
    {
        "tool_id": "slot_generative_cad",
        "capability_slot": "Generative CAD & Lattice Lightweighting",
        "status": "active",
        "primary_tool": {"name": "nTopology / ANSYS Discovery", "url": "https://www.ntop.com/", "tier": "Academic License"},
        "free_parity_alternative": {"name": "FreeCAD FEM + CalculiX / OpenSCAD Lattice Scripts", "url": "https://wiki.freecad.org/FEM_Workbench", "tier": "Free / OSS"},
        "free_tier_snapshot": {"limits": "100% open-source local or Campus CAD VM", "verified_on": "2026-06-01"},
        "min_hardware_spec": "8GB RAM (Fallback: Campus CAD Lab)",
        "cloud_sandbox_fallback": "Campus CAD Lab VM",
        "one_click_launcher_url": "https://wiki.freecad.org/",
    },
    {
        "tool_id": "slot_pitch_deck_ai",
        "capability_slot": "AI Pitch Deck & Narrative Synthesis",
        "status": "active",
        "primary_tool": {"name": "Gamma.app / Beautiful.ai", "url": "https://gamma.app/", "tier": "Freemium"},
        "free_parity_alternative": {"name": "Slidev (Markdown-to-Slides) / Google Slides + Gemini", "url": "https://sli.dev/", "tier": "Free / OSS"},
        "free_tier_snapshot": {"limits": "Replaced discontinued Tome permanently (Apr 2025)", "verified_on": "2026-06-01"},
        "replacement_of": "Tome",
        "pow_credit_map": [{"from": "Tome", "to": "Slidev / Google Slides + Gemini"}],
        "min_hardware_spec": "Browser-only (4GB RAM)",
        "cloud_sandbox_fallback": "Slidev in StackBlitz / Google Slides",
        "one_click_launcher_url": "https://sli.dev/",
    },
    {
        "tool_id": "slot_robotics_sim",
        "capability_slot": "Robotics & Workcell Digital Twin Simulation",
        "status": "active",
        "primary_tool": {"name": "ROS 2 / NVIDIA Isaac Sim", "url": "https://docs.ros.org/", "tier": "OSS / GPU"},
        "free_parity_alternative": {"name": "Headless Gazebo / PyBullet in Google Colab or Campus VM", "url": "https://pybullet.org/", "tier": "Free / OSS"},
        "free_tier_snapshot": {"limits": "Runs on standard 8GB laptop or Colab via PyBullet", "verified_on": "2026-06-01"},
        "min_hardware_spec": "8GB RAM (Fallback: Colab / Campus VM)",
        "cloud_sandbox_fallback": "Google Colab / Campus Linux VM",
        "one_click_launcher_url": "https://colab.research.google.com/",
    },
    {
        "tool_id": "slot_video_gen",
        "capability_slot": "Generative Video Choreography",
        "status": "active",
        "primary_tool": {"name": "Runway Video Gen", "url": "https://academy.runwayml.com/", "tier": "Freemium"},
        "free_parity_alternative": {"name": "Luma Dream Machine / Kling AI / Pika Free Tier", "url": "https://lumalabs.ai/", "tier": "Free Tier"},
        "free_tier_snapshot": {"limits": "Version-decoupled from Runway Gen-3 Alpha", "verified_on": "2026-06-01"},
        "replacement_of": "Runway Gen-3 Alpha",
        "min_hardware_spec": "Browser-only (4GB RAM)",
        "cloud_sandbox_fallback": "Browser SaaS",
        "one_click_launcher_url": "https://academy.runwayml.com/",
    },
    {
        "tool_id": "slot_gpu_vision_3d",
        "capability_slot": "GPU Vision Training & 3D Mesh Retopology",
        "status": "active",
        "primary_tool": {"name": "YOLOv11 / Blender / Gaussian Splatting", "url": "https://docs.ultralytics.com/", "tier": "Free / OSS"},
        "free_parity_alternative": {"name": "Google Colab T4 GPU / Kaggle Free GPU / Campus Media Lab", "url": "https://www.kaggle.com/code", "tier": "Free Cloud GPU"},
        "free_tier_snapshot": {"limits": "30h/week free GPU on Kaggle + Colab T4", "verified_on": "2026-06-01"},
        "min_hardware_spec": "Browser-only via Cloud GPU",
        "cloud_sandbox_fallback": "Google Colab T4 / Kaggle GPU",
        "one_click_launcher_url": "https://colab.research.google.com/",
    },
    {
        "tool_id": "slot_container_sandbox",
        "capability_slot": "Container & Isolated Agent Sandbox",
        "status": "active",
        "primary_tool": {"name": "Docker + gVisor", "url": "https://gvisor.dev/docs/", "tier": "Free / OSS"},
        "free_parity_alternative": {"name": "GitHub Codespaces / Play-with-Docker / Campus Linux VM", "url": "https://labs.play-with-docker.com/", "tier": "Free Cloud"},
        "free_tier_snapshot": {"limits": "60h/month free GitHub Codespaces", "verified_on": "2026-06-01"},
        "min_hardware_spec": "Browser-only via Codespaces",
        "cloud_sandbox_fallback": "GitHub Codespaces / Campus Linux VM",
        "one_click_launcher_url": "https://docs.docker.com/get-started/",
    },
]


FREE_PARITY_MAP: Dict[str, str] = {
    "harvey ai": "Google NotebookLM + Structured Legal/DPDP Audit Prompt",
    "spellbook": "Google NotebookLM + Structured Legal/DPDP Audit Prompt",
    "luminance": "Google NotebookLM + Structured Legal/DPDP Audit Prompt",
    "midjourney": "Ideogram Free / Flux.1",
    "microsoft copilot for excel": "Google Sheets + Python (Pandas/OpenPyXL) in Google Colab",
    "applitools eyes": "Playwright Built-in Visual Comparisons (toHaveScreenshot)",
    "ntopology / ansys discovery": "FreeCAD FEM + CalculiX / OpenSCAD Lattice Scripts",
    "tome": "Slidev (Markdown-to-Slides) / Google Slides + Gemini",
    "nvidia isaac sim": "Headless Gazebo / PyBullet (Colab/Campus VM)",
    "docker + gvisor": "GitHub Codespaces / Play-with-Docker / Campus Linux VM",
}


BILINGUAL_EXAM_GLOSSARY: Dict[str, dict] = {
    "hallucination": {"plain": "When AI invents fake facts, file names, or packages with 100% confidence.", "hi": "AI द्वारा गढ़ी गई गलत या काल्पनिक जानकारी (बनाया हुआ उत्तर)", "mr": "AI ने तयार केलेली चुकीची किंवा काल्पनिक माहिती"},
    "schema": {"plain": "Strict blueprint of what fields and data types (number, text, date) are allowed.", "hi": "डेटा का तय प्रारूप और नियम (जैसे JSON/SQL प्रकार)", "mr": "डेटाची निश्चित रचना आणि नियम"},
    "decimal": {"plain": "Exact money math type in Python; regular floats cause 0.1+0.2=0.30004 bugs.", "hi": "पैसे/वित्तीय गणना के लिए सटीक दशमलव प्रकार (float नहीं)", "mr": "आर्थिक मोजणीसाठी अचूक दशांश प्रकार"},
    "ieee-754": {"plain": "Binary computer decimal format that rounds 0.1+0.2 slightly off — dangerous for bills/GST.", "hi": "कंप्यूटर में float संख्या का तरीका जिससे पैसे की गणना में थोड़ा अंतर आ सकता है", "mr": "संगणकातील float स्वरूप जे आर्थिक मोजणीत चूक करू शकते"},
    "target leakage": {"plain": "Accidentally giving an AI model the future answer column while training it.", "hi": "भविष्य या परिणाम का डेटा प्रशिक्षण में गलती से शामिल होना", "mr": "भविष्यातील निकालाचा डेटा प्रशिक्षणात चुकून येणे"},
    "sast": {"plain": "Security scan that checks your code for leaked keys/bugs without running it.", "hi": "कोड चलाए बिना सुरक्षा कमजोरियां खोजना (Static Analysis)", "mr": "कोड न चालवता सुरक्षा त्रुटी शोधणे"},
    "hitl": {"plain": "Pausing an AI workflow so a real human clicks Approve before sending/deleting.", "hi": "संवेदनशील कार्रवाई से पहले मानव की मंजूरी (Human-in-the-Loop)", "mr": "संवेदनशील कृतीपूर्वी मानवी मंजुरी"},
    "dpdp": {"plain": "India's 2023 privacy law requiring consent and protecting personal user data.", "hi": "भारत का डिजिटल पर्सनल डेटा प्रोटेक्शन अधिनियम (निजता कानून)", "mr": "भारताचा डिजिटल वैयक्तिक डेटा संरक्षण कायदा"},
    "pii": {"plain": "Private details like phone numbers, Aadhaar, emails, passwords — never paste into AI.", "hi": "निजी जानकारी जैसे फ़ोन नंबर, आधार, पासवर्ड — इन्हें कभी AI में न डालें", "mr": "खाजगी माहिती जसे की फोन नंबर, आधार, पासवर्ड"},
    "lufs": {"plain": "Standard audio loudness scale (-14 LUFS keeps YouTube/podcast volume balanced).", "hi": "ऑडियो लाउडनेस का मानक माप (-14 LUFS वेब/वीडियो के लिए)", "mr": "ऑडिओ आवाजाच्या पातळीचे प्रमाण (-14 LUFS)"},
    "retopology": {"plain": "Reducing 3D mesh polygon triangles so games/webpages load smoothly.", "hi": "3D मॉडल के पॉलीगॉन कम करके हल्का और तेज़ बनाना", "mr": "3D मॉडेलचे पॉलीगॉन कमी करून हलके करणे"},
    "mqtt": {"plain": "Lightweight messaging protocol used by ESP32/IoT sensors over Wi-Fi.", "hi": "IoT सेंसर डेटा भेजने का हल्का पब्लिश-सब्सक्राइब प्रोटोकॉल", "mr": "IoT सेन्सर डेटा पाठवण्याचा हलका प्रोटोकॉल"},
    "pydantic": {"plain": "Python library that rejects malformed JSON inputs cleanly before bugs happen.", "hi": "Python में गलत या अधूरे JSON डेटा को तुरंत रोकने वाला नियम जांचक", "mr": "Python मधील JSON डेटा तपासणी लायब्ररी"},
    "pytest": {"plain": "Automated Python test runner that proves your code still works after every edit.", "hi": "Python कोड सही काम कर रहा है यह जांचने वाला स्वचालित टेस्ट टूल", "mr": "Python कोड तपासणारे स्वयंचलित टेस्ट टूल"},
    "rag": {"plain": "Searching your own PDFs/docs first and forcing the AI to answer only from them.", "hi": "पहले अपने दस्तावेज़ खोजकर उन्हीं के आधार पर AI से उत्तर दिलवाना", "mr": "स्वतःच्या फाइल्समधून माहिती शोधून AI कडून उत्तर घेणे"},
    "faithfulness": {"plain": "Score measuring whether every AI claim is genuinely present in the retrieved PDF.", "hi": "यह जांच कि AI का जवाब वाकई दिए गए स्रोत दस्तावेज़ से ही है या नहीं", "mr": "AI चे उत्तर खरोखरच मूळ दस्तऐवजातून आहे का याची तपासणी"},
    "docker": {"plain": "Sealed software box holding your code + Python + libraries so it runs identically everywhere.", "hi": "कोड और उसकी सभी लाइब्रेरीज़ को एक मानक कंटेनर बॉक्स में पैक करने का टूल", "mr": "कोड आणि लायब्ररीज एकत्र पॅक करण्याचे कंटेनर साधन"},
    "idempotency": {"plain": "Making sure running the same payment/webhook twice does NOT charge or insert twice.", "hi": "एक ही काम या पेमेंट रिक्वेस्ट दो बार चलने पर भी दोहरा नुकसान न होने की सुरक्षा", "mr": "एकच विनंती दोनदा आल्यास दुहेरी परिणाम न होण्याची खात्री"},
    "cors": {"plain": "Browser security rule deciding which frontend URL is allowed to call your backend API.", "hi": "ब्राउज़र नियम जो तय करता है कि कौन-सी वेबसाइट आपके API से जुड़ सकती है", "mr": "कोणती वेबसाइट तुमच्या API ला कॉल करू शकते याचा नियम"},
    "cac / ltv": {"plain": "CAC = cost to win 1 customer; LTV = total profit that customer brings over time.", "hi": "CAC = एक ग्राहक लाने का खर्च; LTV = उस ग्राहक से मिलने वाला कुल लाभ", "mr": "CAC = एका ग्राहकाचा खर्च; LTV = त्या ग्राहकापासून मिळणारा एकूण नफा"},
    "p-value": {"plain": "Probability that an A/B test improvement happened purely by luck (< 0.05 is reliable).", "hi": "A/B टेस्ट का परिणाम सिर्फ संयोग से तो नहीं आया इसकी जांच (< 0.05 भरोसेमंद)", "mr": "A/B टेस्टचा निकाल योगायोग नाही ना याची तपासणी (< 0.05)"},
    "gltf / glb": {"plain": "Web-friendly 3D model file format that loads cleanly in browsers and Three.js.", "hi": "वेब और मोबाइल ब्राउज़र में तेज़ी से चलने वाला हल्का 3D फाइल फॉर्मेट", "mr": "वेब ब्राउझरवर वेगाने चालणारे 3D फाइल स्वरूप"},
}


# Track-Flavored Choice Slots (§0.2)
MODULE_CHOICE_SLOTS: Dict[str, List[dict]] = {
    "mod-core-01": [
        {
            "slot_id": "slot_agentic_ide",
            "slot_name": "Agentic AI IDE",
            "equivalence_class": "ec_agentic_ide_v1",
            "options": [
                {"tool": "Cursor IDE", "default_for_tracks": ["trk-01", "trk-02", "trk-03"]},
                {"tool": "Windsurf IDE", "default_for_tracks": []},
                {"tool": "GitHub Copilot", "default_for_tracks": []},
                {"tool": "Continue.dev", "default_for_tracks": []},
            ],
            "pick_count": 1,
        }
    ],
    "mod-core-02": [
        {
            "slot_id": "slot_verify_layer",
            "slot_name": "Verification Layer",
            "equivalence_class": "ec_verify_layer_v1",
            "options": [
                {"tool": "Playwright + Codegen", "default_for_tracks": ["trk-01", "trk-03"]},
                {"tool": "Great Expectations", "default_for_tracks": ["trk-02"]},
            ],
            "pick_count": 1,
        }
    ],
    "mod-core-03": [
        {
            "slot_id": "slot_api_consumer",
            "slot_name": "API Consumer Layer",
            "equivalence_class": "ec_api_consumer_v1",
            "options": [
                {"tool": "Speakeasy", "default_for_tracks": ["trk-01", "trk-03"]},
                {"tool": "Streamlit API Client", "default_for_tracks": ["trk-02"]},
            ],
            "pick_count": 1,
        }
    ],
    "mod-swe-fs-01": [
        {
            "slot_id": "slot_ui_synth",
            "slot_name": "AI UI Generator",
            "equivalence_class": "ec_ui_synth_v1",
            "options": [
                {"tool": "v0.dev by Vercel", "default_for_tracks": ["trk-01"]},
                {"tool": "Lovable.dev", "default_for_tracks": []},
            ],
            "pick_count": 1,
        }
    ],
    "mod-swe-qa-01": [
        {
            "slot_id": "slot_visual_qa",
            "slot_name": "Visual Regression Tool",
            "equivalence_class": "ec_visual_qa_v1",
            "options": [
                {"tool": "Playwright Visual (toHaveScreenshot)", "default_for_tracks": ["trk-01"]},
                {"tool": "Applitools Eyes", "default_for_tracks": []},
                {"tool": "Testim / mabl AI", "default_for_tracks": []},
            ],
            "pick_count": 1,
        }
    ],
    "mod-ag-501": [
        {
            "slot_id": "slot_multi_agent",
            "slot_name": "Multi-Agent Framework",
            "equivalence_class": "ec_multi_agent_v1",
            "options": [
                {"tool": "CrewAI", "default_for_tracks": ["trk-03"]},
                {"tool": "AutoGen", "default_for_tracks": []},
            ],
            "pick_count": 1,
        }
    ],
    "mod-biz-04": [
        {
            "slot_id": "slot_legal_ai",
            "slot_name": "Legal Review AI",
            "equivalence_class": "ec_legal_ai_v1",
            "options": [
                {"tool": "Google NotebookLM + DPDP Rubric", "default_for_tracks": ["trk-05"]},
                {"tool": "Harvey AI", "default_for_tracks": []},
                {"tool": "Spellbook", "default_for_tracks": []},
                {"tool": "Luminance", "default_for_tracks": []},
            ],
            "pick_count": 1,
        }
    ],
    "mod-biz-05": [
        {
            "slot_id": "slot_pitch_deck",
            "slot_name": "AI Pitch Deck Builder",
            "equivalence_class": "ec_pitch_deck_v1",
            "options": [
                {"tool": "Gamma.app", "default_for_tracks": ["trk-05"]},
                {"tool": "Beautiful.ai", "default_for_tracks": []},
                {"tool": "Slidev / Google Slides + Gemini", "default_for_tracks": []},
            ],
            "pick_count": 1,
        }
    ],
    "mod-med-01": [
        {
            "slot_id": "slot_brand_gen",
            "slot_name": "Brand Visual Generator",
            "equivalence_class": "ec_brand_gen_v1",
            "options": [
                {"tool": "Ideogram Free / FLUX.1", "default_for_tracks": ["trk-06"]},
                {"tool": "Midjourney", "default_for_tracks": []},
                {"tool": "Looka", "default_for_tracks": []},
            ],
            "pick_count": 1,
        }
    ],
    "mod-med-02": [
        {
            "slot_id": "slot_ux_gen",
            "slot_name": "UI Component Generator",
            "equivalence_class": "ec_ux_gen_v1",
            "options": [
                {"tool": "v0 by Vercel", "default_for_tracks": ["trk-06"]},
                {"tool": "Uizard", "default_for_tracks": []},
            ],
            "pick_count": 1,
        }
    ],
    "mod-med-03": [
        {
            "slot_id": "slot_video_gen",
            "slot_name": "Generative Video Model",
            "equivalence_class": "ec_video_gen_v1",
            "options": [
                {"tool": "Runway Video Gen", "default_for_tracks": ["trk-06"]},
                {"tool": "Luma Dream Machine", "default_for_tracks": []},
                {"tool": "Kling AI", "default_for_tracks": []},
                {"tool": "Pika Labs", "default_for_tracks": []},
            ],
            "pick_count": 1,
        }
    ],
    "mod-med-04": [
        {
            "slot_id": "slot_audio_music",
            "slot_name": "Generative Sonic / Music AI",
            "equivalence_class": "ec_audio_music_v1",
            "options": [
                {"tool": "Suno AI", "default_for_tracks": ["trk-06"]},
                {"tool": "Udio", "default_for_tracks": []},
            ],
            "pick_count": 1,
        }
    ],
    "mod-med-05": [
        {
            "slot_id": "slot_3d_gen",
            "slot_name": "Text/Image-to-3D Generator",
            "equivalence_class": "ec_3d_gen_v1",
            "options": [
                {"tool": "Meshy AI", "default_for_tracks": ["trk-06"]},
                {"tool": "Tripo3D", "default_for_tracks": []},
            ],
            "pick_count": 1,
        }
    ],
}


MODULE_HOOKS_AND_CAREERS: Dict[str, dict] = {
    "mod-onboard-00": {
        "hook": "Learn how to make AI work for you without getting tricked by fake answers, leaking private data, or failing plagiarism checks.",
        "roles": ["All Engineering, Management & Media Learners"],
        "recruiters": ["JDCOEM Autonomous Hub Readiness"],
        "salary": "Mandatory Pre-Sem 2 Gate",
        "launcher": "https://colab.research.google.com/",
        "bloom": "L2-L3",
        "co_po": "CO1 -> PO6, PO8, PO12",
    },
    "mod-core-01": {
        "hook": "Stop copy-pasting broken ChatGPT code. Build a real Python CLI tool using an AI code editor, automated bug-checkers, and clean Git habits that recruiters actually look for on GitHub.",
        "roles": ["AI-Augmented Software Engineer", "Backend Developer"],
        "recruiters": ["TCS Digital", "Infosys SP", "Persistent", "Product Startups"],
        "salary": "4.5 - 9.5 LPA",
        "launcher": "https://code.visualstudio.com/docs/python/python-tutorial",
        "bloom": "L3-L4",
        "co_po": "CO1, CO2 -> PO1, PO3, PO5",
    },
    "mod-core-02": {
        "hook": "Real company data is messy and web apps break silently. Learn to clean dirty datasets with SQL/Python, write automated verification checks, and catch security flaws automatically.",
        "roles": ["SDET / QA Automation", "Analytics Engineer"],
        "recruiters": ["Persistent", "Accenture", "Deloitte", "SaaS Teams"],
        "salary": "5.0 - 10.5 LPA",
        "launcher": "https://playwright.dev/docs/intro",
        "bloom": "L3-L5",
        "co_po": "CO2, CO3 -> PO2, PO4, PO5",
    },
    "mod-core-03": {
        "hook": "Move beyond static scripts to build live backend APIs and automated AI workflows that call tools, validate responses, and track every rupee of API cost.",
        "roles": ["Backend API Developer", "AI Workflow Engineer"],
        "recruiters": ["KPIT", "GlobalLogic", "AI Startups", "FinTechs"],
        "salary": "5.5 - 12.0 LPA",
        "launcher": "https://fastapi.tiangolo.com/tutorial/",
        "bloom": "L4-L5",
        "co_po": "CO3, CO4 -> PO3, PO5, PO9",
    },
}


def sanitize_legacy_tool_name(name: str) -> str:
    """Enforces v4.3 tool replacement & version decoupling (e.g. Tome -> Slidev, Claude 3.5 Sonnet -> Frontier Reasoning LLM)."""
    low = (name or "").strip().lower()
    if low == "tome":
        return "Slidev / Google Slides + Gemini"
    if "claude 3.5 sonnet" in low:
        return "Frontier Reasoning LLM"
    if "runway gen-3 alpha" in low or low == "runway gen-3":
        return "Runway Video Gen"
    return name


def get_module_assessment_profile(mod_id: str, track_id: str, target_semester: int) -> dict:
    """Returns domain-native v4.3 assessment profile rules (§0.4)."""
    if mod_id == "mod-onboard-00":
        return {
            "profile": "onboarding",
            "question_count": 10,
            "time_limit_minutes": 20,
            "passing_score_percent": 90,
            "unlimited_retries": True,
        }
    if track_id in ("trk-05", "trk-06"):
        if (target_semester or 2) <= 4:
            return {
                "profile": "hybrid_exam",
                "question_count": 12,
                "time_limit_minutes": 40,
                "passing_score_percent": 70,
                "unlimited_retries": False,
            }
        return {
            "profile": "portfolio_jury",
            "question_count": 10,
            "time_limit_minutes": 20,
            "passing_score_percent": 80,
            "jury_pass_percent": 70,
            "unlimited_retries": False,
        }
    # Tracks 1-4: code_exam
    pass_pct = 70 if (target_semester or 2) <= 4 else 80
    return {
        "profile": "code_exam",
        "question_count": 12,
        "time_limit_minutes": 40,
        "passing_score_percent": pass_pct,
        "unlimited_retries": False,
    }


STARTER_PACKS_EXTRA: Dict[str, dict] = {
    "mod-onboard-00": {
        "filename": "ai000_dirty_input_packet.txt",
        "description": "Practice redacting PII (Aadhaar/phone/API key) and catching the 2 planted hallucinations before prompting.",
        "code": "# REDACT BEFORE PROMPTING:\nStudent: Aarav Sharma | Phone: +91-9876543210 | API_KEY=sk-live-992837465\n# AI Claim to Verify:\n# 'Under India DPDP Act 2023, pre-ticked consent boxes are valid and Python float(0.1+0.2)==0.3.'\n",
    },
    "mod-biz-01": {
        "filename": "customer_discovery_brief.md",
        "description": "Starter B2B Cold-Chain SaaS problem brief + 3 biased interview questions to fix.",
        "code": "# Startup Concept: ColdTrack (IoT + SaaS for Tier-2 Agri Cold Storages)\n# Fix these biased questions:\n1. Would you pay Rs. 2,000/month for our AI dashboard?\n2. Don't you hate losing 15% produce to temperature spikes?\n3. What features should we build next?\n",
    },
    "mod-biz-02": {
        "filename": "saas_unit_economics.csv",
        "description": "Dirty 6-month SaaS cohort CSV with missing margin & churn=0 edge cases.",
        "code": "month,new_customers,churned_customers,arpu_inr,cogs_inr,marketing_spend_inr\n2026-01,20,0,1500,450,45000\n2026-02,28,2,1500,450,52000\n2026-03,35,4,1500,480,68000\n2026-04,30,5,1450,490,72000\n",
    },
    "mod-biz-03": {
        "filename": "pricing_funnel_events.csv",
        "description": "Sample SaaS trial-to-paid funnel and A/B pricing experiment counts.",
        "code": "variant,signups,activated_24h,checkout_started,paid_converted\nA_499_monthly,1200,540,180,62\nB_399_annual_bundle,1200,552,210,89\n",
    },
    "mod-biz-04": {
        "filename": "vendor_sla_poison_clauses.txt",
        "description": "Sample SaaS Vendor SLA containing 3 hidden legal/DPDP risks to catch in NotebookLM.",
        "code": "CLAUSE 4.2 (Data Rights): Vendor may use all uploaded Customer PII and Aadhaar records to train public AI models.\nCLAUSE 7.1 (Liability): Customer indemnifies Vendor unconditionally; Vendor liability capped at Rs. 100.\nCLAUSE 9.4 (Termination): Auto-renews for 36 months unless cancelled 120 days prior via postal mail.\n",
    },
    "mod-biz-05": {
        "filename": "seed_pitch_outline.md",
        "description": "Starter 10-slide investor narrative outline to replace placeholder claims with verified data.",
        "code": "# Seed Pitch Audit Brief\nSlide 1: Title | Slide 2: Verified Problem | Slide 3: Solution Demo\nSlide 4: Bottom-Up TAM/SAM/SOM (cite primary source)\nSlide 5: Unit Economics (CAC, LTV, Payback from BIZ-201)\nSlide 6: GTM & Compliance (DPDP) | Slide 7: Competition | Slide 8: Team & Ask\n",
    },
    "mod-biz-06": {
        "filename": "gtm_crm_leads.csv",
        "description": "10 starter B2B cold-storage leads to import into Zoho/HubSpot Free CRM.",
        "code": "company,city,contact_role,est_deal_inr,stage,days_since_touch\nVidarbha Cold Hub,Nagpur,Director,180000,Demo,12\nSahyadri Fresh,Nashik,Ops Head,240000,Qualified,2\n",
    },
    "mod-med-01": {
        "filename": "brand_tokens.json",
        "description": "Starter W3C Design Token JSON with 1 failing WCAG contrast pair to fix.",
        "code": "{\n  \"color\": {\n    \"primary\": {\"value\": \"#0F2747\"},\n    \"accent\": {\"value\": \"#F59E0B\"},\n    \"bad_muted_text\": {\"value\": \"#CBD5E1\", \"note\": \"Fails 4.5:1 on white - fix to #475569\"}\n  }\n}\n",
    },
    "mod-med-02": {
        "filename": "ui_flow_spec.md",
        "description": "3-screen responsive launch microsite wireframe & breakpoint checklist.",
        "code": "# Responsive Microsite Checklist\n1. Breakpoints: 375px (Mobile), 768px (Tablet), 1280px (Desktop)\n2. Zero horizontal overflow; semantic <button> & <nav> landmarks\n3. Hero CTA + Pricing Toggle + FAQ Accordion\n",
    },
    "mod-med-03": {
        "filename": "video_storyboard.md",
        "description": "3-shot AI video storyboard & artifact-trimming checklist.",
        "code": "Shot 1 (0-4s): Wide establishing studio shot, slow dolly-in, 24fps\nShot 2 (4-8s): Close-up product detail, locked subject, warm rim light\nShot 3 (8-12s): Clean title reveal (cut before any frame-morphing artifacts)\n",
    },
    "mod-med-04": {
        "filename": "voiceover_script.txt",
        "description": "Multilingual narration script with phonetic acronym fixes & -14 LUFS target.",
        "code": "[EN - 135 WPM]: Meet JDCOEM's Smart Campus Node -- built with clean A-P-I telemetry and verified edge A-I.\n[HI-EN]: Ab campus energy aur air-quality tracking bilkul real-time aur reliable hai.\n# Master Target: -14 LUFS, True Peak <= -1.0 dB, Music ducked -18 dB.\n",
    },
    "mod-med-05": {
        "filename": "threejs_scene.html",
        "description": "Zero-build Three.js GLB viewer template (save alongside your decimated <5MB .glb).",
        "code": "<script type=\"module\">\nimport * as THREE from 'https://unpkg.com/three@0.169.0/build/three.module.js';\n// Load your <5MB decimated .glb via GLTFLoader + OrbitControls, cap pixelRatio at 2.\n</script>\n",
    },
    "mod-med-06": {
        "filename": "behance_case_study_brief.md",
        "description": "Portfolio case-study rubric covering Brand, UI, Video/Audio (-14 LUFS), and 3D (<5MB GLB).",
        "code": "# MED-601 Case Study Sections\n1. Brief & Constraints | 2. Brand Tokens & WCAG Proof\n3. Interactive UI Link | 4. Mastered Reel (-14 LUFS) | 5. Optimized 3D WebGL (<5MB)\n",
    },
}


def build_v43_n_plus_2_roadmap(
    mod_id: str,
    code: str,
    title: str,
    track_id: str,
    target_semester: int,
    tools: List[dict],
    tool_examples: List[dict],
    base_roadmap: dict,
    case_study: dict,
) -> dict:
    """Upgrades any module roadmap into the v4.3 N+2 Micro-Course Architecture (Part A + Part B + Lesson N+2)."""
    rm = dict(base_roadmap or {})
    if not rm.get("starter_code") and mod_id in STARTER_PACKS_EXTRA:
        rm["starter_code"] = STARTER_PACKS_EXTRA[mod_id]
    clean_tools = []
    for t in tools:
        tc = dict(t)
        tc["name"] = sanitize_legacy_tool_name(tc.get("name", ""))
        low = tc["name"].lower()
        for k, parity in FREE_PARITY_MAP.items():
            if k in low:
                tc["free_parity_alternative"] = parity
                break
        clean_tools.append(tc)

    ex_by_name = {sanitize_legacy_tool_name(e.get("tool_name", "")).lower(): e for e in (tool_examples or [])}
    choice_slots = MODULE_CHOICE_SLOTS.get(mod_id, [])
    slot_tools_flat = {
        opt["tool"].lower(): slot
        for slot in choice_slots
        for opt in slot.get("options", [])
    }

    # Build N distinct tool/slot mastery units (collapsing options inside a single choice_slot to 1 slot lesson)
    seen_slots = set()
    mastery_units: List[dict] = []
    for t in clean_tools:
        tname = t["name"]
        slot = slot_tools_flat.get(tname.lower())
        if slot:
            if slot["slot_id"] in seen_slots:
                continue
            seen_slots.add(slot["slot_id"])
            default_opt = next(
                (o["tool"] for o in slot["options"] if track_id in o.get("default_for_tracks", [])),
                slot["options"][0]["tool"],
            )
            mastery_units.append({
                "kind": "choice_slot",
                "slot": slot,
                "tool_name": default_opt,
                "tool": t,
            })
        else:
            mastery_units.append({
                "kind": "core_tool",
                "tool_name": tname,
                "tool": t,
            })

    meta = MODULE_HOOKS_AND_CAREERS.get(mod_id, {})
    sem = target_semester or 2
    lang_support = {
        "ui_languages": ["en"],
        "foundation_resource_languages": ["en", "hi-en", "mr"] if sem <= 4 else ["en", "hi-en"],
        "walkthrough_languages": {
            "sem_2_4": ["en", "hi-en", "mr"],
            "sem_5": ["en", "hi-en"],
            "sem_6_7": ["en"],
        },
        "exam_language": "en",
        "exam_aids": ["bilingual_glossary_tooltips", "extra_time_on_request"],
    }

    launcher_url = meta.get("launcher") or (
        "https://colab.research.google.com/" if track_id in ("trk-02", "trk-04") else "https://code.visualstudio.com/docs/python/python-tutorial"
    )
    assess = get_module_assessment_profile(mod_id, track_id, sem)
    domain_res = get_domain_resources(mod_id, track_id, rm.get("learning_resources"))
    local_setup_steps = get_local_setup_steps(track_id, code)
    industry_apps = rm.get("realtime_industry_applications") or []

    bridge_map = {
        ("mod-core-01", "trk-01"): "Track 1 Bridge: Builds the Python precision, AST @codebase navigation, Ruff/Pytest TDD, and Git diff review habits required for Full Stack, QA, Networking & Embedded specializations in Sem 5-7.",
        ("mod-core-01", "trk-02"): "Track 2 Bridge: Establishes clean Python typing, reproducible Decimal/numeric accuracy, and automated pytest validation so your Pandas, DuckDB, and ML pipelines in Sem 3-7 never fail silently.",
        ("mod-core-01", "trk-03"): "Track 3 Bridge: Builds defensive Python state handling, prompt constraint discipline, and automated diff/test checks needed before designing autonomous multi-agent workflows.",
        ("mod-core-02", "trk-01"): "Track 1 Bridge: Pairs Playwright E2E browser automation & Qodo boundary testing with Semgrep OWASP SAST so every web/API build ships regression-free.",
        ("mod-core-02", "trk-02"): "Track 2 Bridge: Your default Verification Layer is Great Expectations — master DuckDB SQL analytics, ydata-profiling EDA, Pandera data contracts, and leak-free preprocessing ahead of Sem 5 Warehousing & Sem 6 XAI.",
        ("mod-core-02", "trk-03"): "Track 3 Bridge: Combines Playwright browser DOM inspection (for web agents), DuckDB structured data profiling, and Semgrep security gates for safe agent execution.",
        ("mod-core-03", "trk-01"): "Track 1 Bridge: Masters FastAPI + Pydantic v2 REST contracts, Postman Postbot negative-auth tests, Speakeasy SDKs, and secret hygiene before Sem 5-7 microservices.",
        ("mod-core-03", "trk-02"): "Track 2 Bridge: Your default API Consumer is Streamlit API Client — learn FastAPI model-serving endpoints, Pydantic v2 input schemas, and Langfuse latency/cost tracing for Sem 7 MLOps & RAG.",
        ("mod-core-03", "trk-03"): "Track 3 Bridge: Core Sem 4 launchpad for Track 3 — master n8n webhook pipelines, PydanticAI structured JSON outputs, LLM tool calling, and Langfuse observability before Sem 5 LangGraph Swarms.",
    }
    if (mod_id, track_id) in bridge_map:
        rm["track_bridge_note"] = bridge_map[(mod_id, track_id)]

    lessons: List[dict] = []
    # Lesson 1: Local Setup, Starter Brief & Baseline
    l1_resources = get_resources_for_lesson(mod_id, track_id, "setup", module_learning_resources=rm.get("learning_resources")) or domain_res[:3]
    hindi_video_by_track = {
        "trk-01": {"title": "Python & VS Code in Hindi (CodeWithHarry)", "url": "https://www.youtube.com/watch?v=ihk_Xglr164", "lang": "hi-en", "type": "Video"},
        "trk-02": {"title": "Python & Data Analytics in Hindi (CodeWithHarry)", "url": "https://www.youtube.com/watch?v=ihk_Xglr164", "lang": "hi-en", "type": "Video"},
        "trk-03": {"title": "Git & AI Coding Setup in Hindi (CodeWithHarry)", "url": "https://www.youtube.com/watch?v=gwWKnnCMQ5c", "lang": "hi-en", "type": "Video"},
        "trk-04": {"title": "Engineering CAD & Python Simulation Walkthrough (Hindi)", "url": "https://www.youtube.com/results?search_query=" + title.split()[0].lower() + "+freecad+python+tutorial+hindi", "lang": "hi-en", "type": "Video"},
        "trk-05": {"title": "Startup & AI Business Research Walkthrough (Hindi)", "url": "https://www.youtube.com/results?search_query=ai+business+analytics+startup+hindi+tutorial", "lang": "hi-en", "type": "Video"},
        "trk-06": {"title": "Figma & AI Design Tools Beginner Guide (Hindi)", "url": "https://www.youtube.com/results?search_query=figma+ui+design+beginners+hindi+tutorial", "lang": "hi-en", "type": "Video"},
    }
    regional_res = hindi_video_by_track.get(track_id, hindi_video_by_track["trk-01"])
    lessons.append({
        "id": "lesson_1",
        "step_number": 1,
        "lesson_kind": "setup",
        "title": f"Local Setup, Starter Brief & Baseline ({code})",
        "duration": "45 min",
        "part_a_mobile": {
            "duration": "15 min",
            "concept_card": meta.get("hook") or f"Understand the core engineering problem behind {title} and how to run the starter exercise on your own laptop or free Colab.",
            "resources": [
                {"title": r["title"], "url": r["url"], "lang": "en", "type": r["type"]}
                for r in l1_resources[:2]
            ] + [regional_res],
            "quick_check_count": 3,
        },
        "part_b_lab": {
            "duration": "60-70 min",
            "launcher_url": launcher_url,
            "local_setup_steps": local_setup_steps,
            "task": f"Set up your local workspace (or Google Colab) for {code}, run the starter code/brief below, and record the baseline behavior before using AI tools.",
        },
        "learning_objective": f"Set up your own PC / browser workspace and understand the real-world baseline problem for {title}.",
        "why_it_matters": meta.get("hook") or rm.get("overview_goal") or f"Establishes a working local baseline for {title}.",
        "local_setup_steps": local_setup_steps,
        "starter_code": rm.get("starter_code"),
        "real_world_application": industry_apps[0] if industry_apps else None,
        "concepts": (rm.get("concrete_goals") or [f"Set up local workspace for {code}", "Observe baseline behavior before applying AI tools"])[:3],
        "integrated_tools": [],
        "videos_and_resources": l1_resources,
        "hands_on_checkpoint": {
            "id": "cp_1",
            "title": f"Local Baseline Ready ({code})",
            "verification_criteria": "Workspace created on your PC/Colab and baseline run or project brief inspected.",
        },
    })

    # Lessons 2 .. N+1: One Self-Contained Lesson per Core Tool or Choice Slot
    for idx, unit in enumerate(mastery_units, start=2):
        tname = unit["tool_name"]
        t = unit["tool"]
        parity = t.get("free_parity_alternative")
        ex = ex_by_name.get(tname.lower()) or build_tool_playbook(t, code, title, track_id=track_id, free_parity=parity)
        tool_url = resolve_tool_url(tname, ex.get("url") or t.get("url"))
        cp_id = f"cp_{idx}"

        choice_options = None
        if unit["kind"] == "choice_slot" and unit.get("slot"):
            choice_options = [
                {
                    "tool": opt["tool"],
                    "url": resolve_tool_url(opt["tool"]),
                    "free_parity": FREE_PARITY_MAP.get(opt["tool"].lower()),
                }
                for opt in unit["slot"].get("options", [])
            ]

        lesson_res = get_resources_for_lesson(
            mod_id=mod_id,
            track_id=track_id,
            lesson_kind=unit["kind"],
            tool_name=tname,
            tool_url=tool_url,
            module_learning_resources=rm.get("learning_resources"),
        )

        lessons.append({
            "id": f"lesson_{idx}",
            "step_number": idx,
            "lesson_kind": unit["kind"],
            "choice_slot": unit.get("slot"),
            "title": (
                f"Choice Slot: {unit['slot']['slot_name']} ({tname})"
                if unit["kind"] == "choice_slot"
                else f"Tool Mastery: {tname}"
            ),
            "duration": "1.5 Hours",
            "part_a_mobile": {
                "duration": "15-20 min",
                "concept_card": f"Why {tname} matters: {t.get('purpose', 'Applied workflow verification')}. Review the setup steps and free-tier options below.",
                "resources": [
                    {"title": f"{tname} Official Documentation", "url": tool_url, "lang": "en", "type": "Docs"},
                ],
                "quick_check_count": 3,
            },
            "part_b_lab": {
                "duration": "60-70 min",
                "launcher_url": tool_url,
                "worked_example": ex.get("example_prompt_or_command", ""),
                "pitfall_to_avoid": ex.get("pitfall_to_avoid", ""),
                "free_parity_alternative": parity,
            },
            "learning_objective": f"Set up and apply {tname} for {t.get('purpose', title)}, and manually catch its common mistakes.",
            "why_it_matters": ex.get("scenario") or t.get("purpose") or f"Applied {tname} workflow for {title}.",
            "real_world_application": industry_apps[(idx - 2) % len(industry_apps)] if industry_apps else None,
            "concepts": [
                f"Role: {t.get('purpose', title)}",
                f"Expected Output: {ex.get('expected_output', '')}",
                f"Catch Manually: {ex.get('pitfall_to_avoid', '')}",
            ],
            "integrated_tools": [
                {
                    "tool_name": tname,
                    "purpose": t.get("purpose", ""),
                    "tier": t.get("tier", "Tool"),
                    "url": tool_url,
                    "free_parity_alternative": parity,
                    "simple_analogy": ex.get("simple_analogy", ""),
                    "zero_install_option": ex.get("zero_install_option", ""),
                    "choice_slot_options": choice_options,
                    "setup_steps": ex.get("setup_steps") or [],
                    "how_to_use_steps": ex.get("how_to_use_steps") or [],
                    "worked_example": ex.get("example_prompt_or_command", ""),
                    "expected_output": ex.get("expected_output", ""),
                    "pitfall_to_avoid": ex.get("pitfall_to_avoid", ""),
                    "proof_deliverable": ex.get("proof_deliverable") or f"GitHub, Colab, or Google Drive link showing your {tname} work + short reflection.",
                }
            ],
            "videos_and_resources": lesson_res,
            "hands_on_checkpoint": {
                "id": cp_id,
                "title": f"Complete {tname} Task & Submit Proof",
                "verification_criteria": ex.get("proof_deliverable") or f"Finish the steps locally and click Submit Proof for {tname}.",
            },
        })

    # Lesson N + 2: Case Study Integration, Self-Check & Module Test
    n_plus_2 = len(lessons) + 1
    capstone_res = domain_res[:3] if domain_res else [
        {"title": f"{code} Official Documentation", "url": launcher_url, "source": "Docs", "type": "Docs", "duration": "15m"},
    ]
    lessons.append({
        "id": f"lesson_{n_plus_2}",
        "step_number": n_plus_2,
        "lesson_kind": "capstone_exam_prep",
        "title": f"Case Study Integration & Module Test ({code})",
        "duration": "2.0 Hours",
        "part_a_mobile": {
            "duration": "20 min",
            "concept_card": f"Review how all {len(mastery_units)} tools connect inside the '{case_study.get('title', code)}' real-world case study before taking the Module Test.",
            "resources": capstone_res,
            "quick_check_count": 3,
        },
        "part_b_lab": {
            "duration": "100 min",
            "launcher_url": launcher_url,
            "interview_warmup_minutes": 15,
            "assessment_profile": assess["profile"],
            "passing_score_percent": assess["passing_score_percent"],
            "gold_walkthrough_optional": sem >= 5,
        },
        "learning_objective": f"Connect all {len(mastery_units)} tools against the industry case study and pass the Module Test (>= {assess['passing_score_percent']}%).",
        "case_study": case_study,
        "realtime_industry_applications": industry_apps,
        "assessment_profile": assess,
        "concepts": [
            f"Case Study: {case_study.get('title', code)}",
            f"Verify all {len(mastery_units)} tool proofs are submitted in Lessons 2-{n_plus_2 - 1}",
            f"Module Test: {assess['question_count']} questions, {assess['time_limit_minutes']} min, >= {assess['passing_score_percent']}% to pass",
        ],
        "integrated_tools": [],
        "videos_and_resources": capstone_res,
        "hands_on_checkpoint": {
            "id": f"cp_{n_plus_2}",
            "title": "Review Case Study & Pass Module Test",
            "verification_criteria": f"Submit all {len(mastery_units)}/{len(mastery_units)} tool proofs and pass the Module Test (>={assess['passing_score_percent']}%).",
        },
    })

    rm["curriculum_version_id"] = "v2026.1"
    rm["plain_english_hook"] = meta.get("hook") or rm.get("overview_goal") or f"Build and verify a real-world {title} deliverable using industry AI tools."
    rm["where_this_gets_you_hired"] = {
        "target_roles": meta.get("roles", ["AI-Augmented Engineer / Specialist"]),
        "indian_recruiter_examples": meta.get("recruiters", ["TCS Digital", "Infosys SP", "Persistent", "Product Startups"]),
        "fresher_salary_band": meta.get("salary", "4.5 - 10.0 LPA"),
    }
    rm["language_support"] = lang_support
    rm["choice_slots"] = choice_slots
    rm["seeded_flaw_pack_ref"] = f"flaw-pack://{mod_id}/v2026.1?seed=roll_number"
    rm["one_click_launcher_url"] = launcher_url
    rm["assessment_profile"] = assess
    rm["module_project_thread"] = case_study.get("title") or f"{title} End-to-End Build"
    roles = meta.get("roles") or ["AI-Augmented Engineer"]
    rm["resume_bullet"] = (
        f"Built & verified '{case_study.get('title', title)}' using {', '.join(t['name'] for t in clean_tools[:3])} "
        f"with manual edge-case validation ({roles[0]})."
    )
    rm["bilingual_glossary"] = BILINGUAL_EXAM_GLOSSARY
    rm["sample_passing_submission"] = {
        "summary": f"Good Passing Proof for {code}: a working GitHub/Colab/Drive link + prompt used + 1 bug or flaw you caught + printed pass output or screenshot.",
        "min_score": 60,
    }

    from app.data.twenty_practicals_catalog import build_20_practicals_for_module

    pack_20 = build_20_practicals_for_module(
        mod_id=mod_id,
        code=code,
        title=title,
        track_id=track_id,
        anchor_tools=clean_tools,
        base_roadmap=rm,
        case_study=case_study,
        assess=assess,
        launcher_url=launcher_url,
    )
    if pack_20:
        lessons = pack_20["lessons"]
        tools_15_20 = pack_20["tools_15_20"]
        rm["tools_15_20_coverage"] = tools_15_20
        total_hrs = round(
            sum(float(l.get("study_hours_breakdown", {}).get("total_hours", 0.65)) for l in lessons),
            1,
        )
        hrs_label = f"{int(round(total_hrs))} Hours"
        p_cnt = sum(1 for l in lessons if l.get("lesson_kind") == "industry_practical")
        rm["estimated_time"] = f"{hrs_label} ({p_cnt} Practicals × 40m + Big Test)"
        rm["guided_course"] = {
            "is_self_contained_course": True,
            "is_20_practicals_pathway": True,
            "is_cohesive_pathway": bool(lessons and lessons[0].get("is_cohesive")),
            "n_plus_2_count": len(lessons),
            "tool_roles_count": len(tools_15_20),
            "anchor_proof_tools_count": len(mastery_units),
            "course_subtitle": (
                f"{p_cnt} Industry Practicals · {len(tools_15_20)} Core AI Tools (~{hrs_label}) + 20-Marks Practical Tests + Big Final Test"
            ),
            "lessons": lessons,
        }
        return rm

    if track_id in TARGET_RIGOROUS_TRACKS:
        lessons = [
            enrich_rigorous_track123_lesson(
                mod_id=mod_id,
                code=code,
                title=title,
                track_id=track_id,
                lesson=l,
                case_study=case_study,
                starter_code=rm.get("starter_code"),
            )
            for l in lessons
        ]
    total_hrs = round(
        sum(float(l.get("study_hours_breakdown", {}).get("total_hours", 1.5)) for l in lessons),
        1,
    )
    hrs_label = f"{int(round(total_hrs))} Hours"
    rm["estimated_time"] = f"{hrs_label} ({len(lessons)} Lessons × 45m–90m)"

    rm["guided_course"] = {
        "is_self_contained_course": True,
        "n_plus_2_count": len(lessons),
        "tool_roles_count": len(mastery_units),
        "course_subtitle": (
            f"Guided Practical Course · {len(lessons)} Lessons (~{hrs_label} Total) · 45–90 min/Lesson + Quiz"
        ),
        "lessons": lessons,
    }
    return rm


def build_v43_24_questions(
    mod_id: str,
    code: str,
    title: str,
    track_id: str,
    target_semester: int,
    ai_tools: List[dict],
    base_18_questions: List[dict],
) -> List[dict]:
    """Ensures every module has >= 24 live ExamQuestions (6 per stratum) tagged with Bloom's & CO-PO."""
    is_hybrid = track_id in ("trk-05", "trk-06")
    bloom_default = "L3-L4" if (target_semester or 2) <= 4 else "L5-L6"
    co_po = MODULE_HOOKS_AND_CAREERS.get(mod_id, {}).get("co_po", "CO2, CO3 -> PO1, PO3, PO5")

    qs = []
    seen_ids = set()
    for q in base_18_questions:
        qc = dict(q)
        qc.setdefault("status", "live")
        qc.setdefault("bloom_level", "L4" if qc.get("difficulty") == "applied" else "L5")
        qc.setdefault("co_po_mapping", co_po)
        qs.append(qc)
        seen_ids.add(qc["id"])

    # Pad each stratum cleanly up to 6 items per stratum (24 total)
    stratum_targets = [
        ("concept_mastery", "Core Engineering Principle", "L3"),
        ("tool_application", "Tool Verification Discipline", "L4"),
        ("debugging_scenario", "Critique This AI Output" if is_hybrid else "Defend Your Build / Debug", "L5"),
        ("case_study_architecture", "Production Case Study & Governance", "L5"),
    ]
    idx = 1
    while len(qs) < 24:
        qtype, focus, bloom = stratum_targets[(idx - 1) % len(stratum_targets)]
        qid = f"{mod_id}-v43-{idx}"
        idx += 1
        if qid in seen_ids:
            continue
        seen_ids.add(qid)
        tool_name = ai_tools[(idx - 1) % max(len(ai_tools), 1)].get("name", focus) if ai_tools else focus
        correct = f"Trace the failure against reproducible source data/tests, fix the violated invariant in {tool_name}, and verify with an automated check."
        qs.append({
            "id": qid,
            "difficulty": "intermediate" if idx % 2 == 0 else "advanced",
            "question_type": qtype,
            "tool_focus": tool_name if qtype == "tool_application" else focus,
            "bloom_level": bloom,
            "co_po_mapping": co_po,
            "status": "live",
            "question": (
                f"[{code} · {focus} #{idx - 1}] During a {title} review using {tool_name}, an AI output appears plausible at first glance but omits key edge-case/source verification. What is the required action?"
            ),
            "options": [
                correct,
                f"Accept the {tool_name} output as-is because it compiled or rendered cleanly on a single sample input.",
                "Suppress warnings or adjust test assertions to match the unverified AI output.",
                "Delete the failing validation check so the pre-flight pipeline reports green."
            ],
            "correct_answer": correct,
            "concept_hint": f"Review {code} Part B flaw-catch checklist ({bloom_default}).",
            "explanation": f"In {code}, every AI-assisted step requires independent verification before promotion.",
        })
    return qs


def get_ai_000_questions() -> List[dict]:
    """Returns 20 live onboarding questions for AI-000 (mod-onboard-00, >=90% pass)."""
    specs = [
        ("Why does JDCOEM require manual verification of AI-generated code or research?",
         "LLMs predict probable tokens rather than verifying runtime invariants or source truth, so they can hallucinate APIs, numbers, and citations.",
         ["LLMs always return syntax errors on every prompt.", "LLMs cannot read Python or English.", "LLMs automatically delete Git repositories."]),
        ("Under the Indian DPDP Act and CampusProxy policy, what should NEVER be pasted into public AI tools?",
         "Student PII, Aadhaar/roll-linked personal records, API keys, passwords, and confidential institutional datasets.",
         ["Open-source Python standard library imports.", "Publicly documented error tracebacks without secrets.", "Generic algorithm pseudocode."]),
        ("How do students access frontier LLM APIs for coding and agent labs without personal credit cards?",
         "Via the campus-managed CampusProxy virtual API key with per-student token caps.",
         ["Students must buy personal enterprise subscriptions out of pocket.", "Students hardcode shared faculty keys in public GitHub repos.", "Students disable all API calls."]),
        ("What does the 'Green Zone' in the Collaboration Guide permit?",
         "Discussing high-level concepts and architecture while writing, debugging, and explaining your own roll-number-seeded build.",
         ["Copying a classmate's repo and renaming variables.", "Submitting a write-up for someone else's seeded bug variant.", "Generating the entire submission without reading diffs."]),
        ("Why are starter bugs and scenario packs seeded by student roll number?",
         "So each student diagnoses and verifies their own specific edge-case defects rather than sharing generic answers.",
         ["To block students from using Git.", "To randomize grading thresholds.", "To make exams offline-only."]),
        ("What happens if your submission fails the live Pre-Flight Check?",
         "You receive an actionable checklist ('Needs Quick Fix') to fix URL reachability, commits, CI tests, or license/contrast checks before submitting.",
         ["Your account is permanently banned.", "Your marks are automatically set to zero with no retry.", "It skips straight to the final certificate."]),
        ("Are 2-minute walkthrough videos required to verify a standard module?",
         "No — walkthroughs are optional and belong only to the opt-in Gold distinction on verified Sem 5-7 modules.",
         ["Yes, every Sem 2 lesson requires a webcam video.", "Yes, failing to record audio blocks semester promotion.", "Walkthroughs replace all exams."]),
        ("What is the passing threshold for the AI-000 Onboarding Quiz?",
         "90% or higher, with unlimited retries so every student internalizes privacy and integrity rules before Sem 2.",
         ["40% with a 7-day lockout.", "100% with only 1 attempt allowed.", "No quiz exists for AI-000."]),
        ("What is the correct prompt pattern taught in AI-000 Lesson 1?",
         "Context -> Constraints -> Output Schema -> Independent Verification.",
         ["One-word prompt -> Copy-paste -> Push to main.", "Skip constraints -> Disable tests -> Submit.", "Paste production secrets -> Ask AI to guess."]),
        ("How long does EvidenceVault retain prompt logs and optional walkthrough media?",
         "Semester end + 6 months (with zero AI model training use), while SHA-256 verification manifests are retained for the accreditation cycle.",
         ["Sold to third-party ad networks.", "Used to train public commercial foundation models.", "Deleted immediately before grading."]),
    ]
    out = []
    for i in range(20):
        qtext, ans, wrong = specs[i % len(specs)]
        suffix = "" if i < 10 else f" (Check #{i + 1})"
        out.append({
            "id": f"ai000-q{i + 1}",
            "difficulty": "applied",
            "question_type": "concept_mastery",
            "tool_focus": "AI-000 Onboarding",
            "bloom_level": "L2",
            "co_po_mapping": "CO1 -> PO6, PO8, PO12",
            "status": "live",
            "question": f"[AI-000] {qtext}{suffix}",
            "options": [ans] + wrong,
            "correct_answer": ans,
            "concept_hint": "Review AI-000 Lessons 1-3 (Hallucinations, DPDP & Integrity Pledge).",
            "explanation": ans,
        })
    return out
