EKO_FINAL_EKO_ALL_MODULES_STREAMLIT_EE_AUTH_FIXED.py


import streamlit as st
import json
import pandas as pd
import numpy as np
import ee
import folium
from folium.plugins import SideBySideLayers
import textwrap

from streamlit_folium import st_folium, folium_static


def html(content, *args, **kwargs):
    """Render HTML without exposing markup as page text.

    Extra arguments are accepted for compatibility with older st.markdown
    calls that used unsafe_allow_html=True.
    """
    st.html(textwrap.dedent(content))


# ============================================================
# EKO - ENVIRONMENTAL KNOWLEDGE & OBSERVATION
# ============================================================

st.set_page_config(
    page_title="EKO | Forest Intelligence",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ============================================================
# GOOGLE EARTH ENGINE PROJECT
# ============================================================

EE_PROJECT = "forest-early-warning-system"


# ============================================================
# EARTH ENGINE INITIALIZATION
# ============================================================

@st.cache_resource
def initialize_earth_engine():

    try:
        # Streamlit Cloud: use the service-account JSON stored in
        # Streamlit Secrets. The secret is never committed to GitHub.
        if "EE_SERVICE_ACCOUNT_JSON" in st.secrets:
            key_data = st.secrets["EE_SERVICE_ACCOUNT_JSON"]
            key_info = json.loads(key_data)
            service_account = key_info["client_email"]

            credentials = ee.ServiceAccountCredentials(
                service_account,
                key_data=key_data
            )

            ee.Initialize(
                credentials=credentials,
                project=EE_PROJECT
            )

            return True, ""

        # Local development: use the normal Earth Engine login.
        ee.Initialize(project=EE_PROJECT)
        return True, ""

    except Exception as e:
        return False, str(e)


ee_ready, ee_error = initialize_earth_engine()


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
<style>

/* =========================================================
   MAIN APP
   ========================================================= */

.stApp {

    background:
        radial-gradient(
            circle at 10% 0%,
            rgba(34,197,94,0.16),
            transparent 30%
        ),
        radial-gradient(
            circle at 90% 15%,
            rgba(16,185,129,0.10),
            transparent 30%
        ),
        #020b07;

    color:#ecfdf5;

}


.block-container {

    max-width:1500px;

    padding-top:1rem;

    padding-bottom:4rem;

}


/* =========================================================
   HIDE DEFAULT STREAMLIT ELEMENTS
   ========================================================= */

#MainMenu {

    visibility:hidden;

}


footer {

    visibility:hidden;

}


header {

    background:transparent !important;

}


/* =========================================================
   SEPARATE HOME ANIMATIONS
   ========================================================= */

.home-animations {
    position:absolute;
    inset:22px;
    display:grid;
    grid-template-columns:1fr 1fr;
    gap:18px;
    z-index:1;
    pointer-events:none;
}

.animation-card {
    position:relative;
    overflow:hidden;
    border:1px solid rgba(74,222,128,0.14);
    border-radius:24px;
    background:rgba(1,12,8,0.42);
    backdrop-filter:blur(2px);
}

.animation-label {
    position:absolute;
    top:16px;
    left:18px;
    z-index:8;
    color:#a7f3d0;
    font-size:10px;
    font-weight:800;
    letter-spacing:1.4px;
}

.tamil-animation .tn-map {
    width:260px;
    height:360px;
    left:50%;
    top:52%;
    opacity:.34;
}

.tn-scan {
    position:absolute;
    width:320px;
    height:320px;
    left:50%;
    top:50%;
    transform:translate(-50%,-50%);
    border:none;
    border-radius:50%;
    box-shadow:0 0 50px rgba(34,197,94,.08);
    animation:tnScan 4s linear infinite;
}

.tn-point {
    position:absolute;
    width:8px;
    height:8px;
    border-radius:50%;
    background:#4ade80;
    box-shadow:0 0 18px #22c55e;
    animation:pointPulse 2s infinite ease-in-out;
}
.point-a {left:42%;top:38%;}
.point-b {left:61%;top:52%;animation-delay:.6s;}
.point-c {left:48%;top:67%;animation-delay:1.2s;}

.satellite-animation {
    background:radial-gradient(circle at center,rgba(16,185,129,.09),rgba(1,12,8,.45) 55%);
}

.orbit {
    position:absolute;
    left:50%;
    top:53%;
    border:1px solid rgba(56,189,248,.22);
    border-radius:50%;
    transform:translate(-50%,-50%) rotate(-18deg);
}
.orbit-one {width:310px;height:170px;animation:orbitSpin 7s linear infinite;}
.orbit-two {width:380px;height:210px;animation:orbitSpin 11s linear infinite reverse;}

.satellite {
    position:absolute;
    z-index:5;
    font-size:28px;
    filter:drop-shadow(0 0 12px rgba(56,189,248,.45));
}
.satellite-one {left:25%;top:29%;animation:satFloat 5s infinite ease-in-out;}
.satellite-two {right:24%;top:54%;animation:satFloat 7s infinite ease-in-out .8s;}
.satellite-three {left:48%;bottom:18%;animation:satFloat 6s infinite ease-in-out 1.5s;}

.signal {
    position:absolute;
    left:50%;
    top:53%;
    width:150px;
    height:150px;
    border:1px solid rgba(56,189,248,.20);
    border-radius:50%;
    transform:translate(-50%,-50%);
    animation:signalPulse 3s infinite ease-out;
}
.signal-two {animation-delay:1.5s;}

@keyframes tnScan {
    from {transform:translate(-50%,-50%) scale(.7);opacity:.15;}
    50% {opacity:.7;}
    to {transform:translate(-50%,-50%) scale(1.15);opacity:.05;}
}
@keyframes pointPulse {
    0%,100% {transform:scale(.8);opacity:.4;}
    50% {transform:scale(1.8);opacity:1;}
}
@keyframes orbitSpin {
    from {transform:translate(-50%,-50%) rotate(0deg);}
    to {transform:translate(-50%,-50%) rotate(360deg);}
}
@keyframes satFloat {
    0%,100% {transform:translate(0,0) rotate(-8deg);}
    50% {transform:translate(18px,-16px) rotate(8deg);}
}
@keyframes signalPulse {
    0% {transform:translate(-50%,-50%) scale(.35);opacity:.65;}
    100% {transform:translate(-50%,-50%) scale(1.5);opacity:0;}
}

@media(max-width:900px) {
    .home-animations {grid-template-columns:1fr;grid-template-rows:1fr 1fr;}
}


/* =========================================================
   NEW EKO HOME LAYOUT
   ========================================================= */
.home-hero {
    position:relative;
    min-height:520px;
    overflow:hidden;
    border:none;
    border-radius:30px;
    background:radial-gradient(circle at center,rgba(5,65,35,.18),rgba(1,10,7,.96) 72%);
    box-shadow:0 25px 80px rgba(0,0,0,.35);
}
.home-glow {
    position:absolute;
    width:420px;
    height:420px;
    left:50%;
    top:50%;
    transform:translate(-50%,-50%);
    border-radius:50%;
    background:rgba(34,197,94,.06);
    filter:blur(45px);
}
.home-animations {inset:18px;}
.home-center {
    position:absolute;
    z-index:20;
    left:50%;
    top:50%;
    transform:translate(-50%,-50%);
    width:min(470px,48%);
    text-align:center;
    pointer-events:none;
}
.home-center .eko-name {
    font-size:72px;
    line-height:1;
    font-weight:950;
    letter-spacing:12px;
    color:#f0fdf4;
    text-shadow:0 0 40px rgba(74,222,128,.35);
}
.home-center .eko-full-name {
    color:#86efac;
    font-size:14px;
    font-weight:700;
    margin-top:10px;
}
.home-center .home-description {
    color:#c7f9dc;
    line-height:1.6;
    font-size:13px;
    margin-top:16px;
}
.tn-caption,.sat-caption {
    position:absolute;
    bottom:16px;
    left:18px;
    right:18px;
    text-align:center;
    color:#6ee7b7;
    font-size:10px;
    letter-spacing:.5px;
}
.selection-header {
    margin:26px 0 12px;
    text-align:center;
}
.selection-kicker {
    color:#4ade80;
    font-size:10px;
    font-weight:900;
    letter-spacing:1.8px;
}
.selection-title {
    color:#ecfdf5;
    font-size:26px;
    font-weight:850;
    margin-top:6px;
}
.selection-subtitle {
    color:#86efac;
    font-size:12px;
    margin-top:5px;
}
.home-features {
    display:flex;
    flex-wrap:wrap;
    justify-content:center;
    gap:9px;
    margin-top:18px;
}
.feature-pill {
    padding:8px 13px;
    border:1px solid rgba(74,222,128,.15);
    border-radius:999px;
    background:rgba(5,30,18,.7);
    color:#a7f3d0;
    font-size:11px;
}

/* =========================================================
   EKO HOME PAGE
   ========================================================= */

.eko-home {

    min-height:82vh;

    position:relative;

    overflow:hidden;

    display:flex;

    justify-content:center;

    align-items:center;

    border-radius:30px;

    border:
        1px solid
        rgba(74,222,128,0.15);

    background:
        radial-gradient(
            circle at center,
            rgba(5,65,35,0.20),
            transparent 45%
        );

}


/* =========================================================
   ANIMATED FOREST PARTICLES
   ========================================================= */

.particle {

    position:absolute;

    width:4px;

    height:4px;

    border-radius:50%;

    background:#4ade80;

    box-shadow:
        0 0 12px #22c55e;

    opacity:0.45;

}


.p1 {

    left:8%;

    top:20%;

    animation:
        float1 8s infinite ease-in-out;

}


.p2 {

    left:18%;

    top:72%;

    animation:
        float2 10s infinite ease-in-out;

}


.p3 {

    right:14%;

    top:25%;

    animation:
        float3 9s infinite ease-in-out;

}


.p4 {

    right:25%;

    bottom:18%;

    animation:
        float1 11s infinite ease-in-out;

}


.p5 {

    left:40%;

    top:12%;

    animation:
        float2 12s infinite ease-in-out;

}


.p6 {

    right:40%;

    bottom:12%;

    animation:
        float3 8s infinite ease-in-out;

}


/* =========================================================
   TAMIL NADU STYLE MONITORING SHAPE
   ========================================================= */

.tn-map {

    position:absolute;

    width:330px;

    height:450px;

    left:50%;

    top:50%;

    transform:
        translate(-50%,-50%)
        rotate(8deg);

    opacity:0.30;

    clip-path:
        polygon(
            47% 0%,
            63% 6%,
            69% 18%,
            76% 29%,
            88% 38%,
            82% 50%,
            91% 63%,
            79% 72%,
            74% 86%,
            61% 96%,
            48% 89%,
            37% 98%,
            25% 87%,
            19% 72%,
            8% 61%,
            16% 47%,
            9% 35%,
            23% 25%,
            28% 12%
        );

    background:
        linear-gradient(
            135deg,
            rgba(34,197,94,0.30),
            rgba(16,185,129,0.04)
        );

    border:
        2px solid #4ade80;

    animation:
        tnPulse 5s infinite ease-in-out;

}


/* =========================================================
   SCANNING CIRCLE
   ========================================================= */

.scan-ring {

    position:absolute;

    width:430px;

    height:430px;

    border:
        1px solid
        rgba(74,222,128,0.22);

    border-radius:50%;

    left:50%;

    top:50%;

    transform:
        translate(-50%,-50%);

    animation:
        scan 5s infinite ease-out;

}


.scan-ring-two {

    animation-delay:
        2.5s;

}


/* =========================================================
   SATELLITES
   ========================================================= */

.satellite {

    position:absolute;

    font-size:28px;

    z-index:3;

    filter:
        drop-shadow(
            0 0 12px
            rgba(74,222,128,0.8)
        );

}


.satellite-one {

    top:20%;

    left:15%;

    animation:
        satelliteOne 12s infinite linear;

}


.satellite-two {

    top:25%;

    right:14%;

    animation:
        satelliteTwo 15s infinite linear;

}


.satellite-three {

    bottom:18%;

    right:22%;

    animation:
        satelliteThree 13s infinite linear;

}


/* =========================================================
   HOME CONTENT
   ========================================================= */

.home-content {

    position:relative;

    z-index:10;

    width:min(600px,90%);

    text-align:center;

}


.eko-name {

    font-size:76px;

    font-weight:950;

    letter-spacing:12px;

    color:#f0fdf4;

    text-shadow:
        0 0 35px
        rgba(74,222,128,0.25);

}


.eko-full-name {

    color:#86efac;

    font-size:15px;

    font-weight:600;

    margin-top:-8px;

}


.home-description {

    color:#a7f3d0;

    line-height:1.7;

    margin:
        15px auto
        28px auto;

}


.selection-card {

    background:
        rgba(2,15,9,0.86);

    border:
        1px solid
        rgba(74,222,128,0.25);

    border-radius:24px;

    padding:25px;

    backdrop-filter:
        blur(20px);

    box-shadow:
        0 20px 70px
        rgba(0,0,0,0.40);

}


/* =========================================================
   DASHBOARD HEADER
   ========================================================= */

.dashboard-header {

    background:
        linear-gradient(
            135deg,
            rgba(5,55,30,0.90),
            rgba(3,22,14,0.96)
        );

    border:
        1px solid
        rgba(74,222,128,0.18);

    border-radius:22px;

    padding:20px 25px;

    margin-bottom:20px;

}


.dashboard-logo {

    font-size:34px;

    font-weight:950;

    letter-spacing:5px;

}


.dashboard-subtitle {

    color:#86efac;

    font-size:12px;

}


/* =========================================================
   PANELS
   ========================================================= */

.panel {

    background:
        linear-gradient(
            145deg,
            rgba(6,29,18,0.96),
            rgba(3,18,11,0.96)
        );

    border:
        1px solid
        rgba(74,222,128,0.14);

    border-radius:20px;

    padding:20px;

    box-shadow:
        0 10px 35px
        rgba(0,0,0,0.20);

}


.panel-title {

    color:#ecfdf5;

    font-size:21px;

    font-weight:850;

    margin-bottom:15px;

}


/* =========================================================
   KPI
   ========================================================= */

.kpi {

    background:
        linear-gradient(
            145deg,
            rgba(7,34,21,0.98),
            rgba(3,18,11,0.98)
        );

    border:
        1px solid
        rgba(74,222,128,0.14);

    border-radius:18px;

    padding:18px;

    min-height:115px;

    transition:
        transform .25s ease,
        box-shadow .25s ease;

}


.kpi:hover {

    transform:
        translateY(-4px);

    box-shadow:
        0 12px 30px
        rgba(0,0,0,0.35);

}


.kpi-label {

    color:#9ca3af;

    font-size:11px;

    font-weight:700;

}


.kpi-value {

    color:#f0fdf4;

    font-size:29px;

    font-weight:900;

    margin-top:7px;

}


/* =========================================================
   AI PANEL
   ========================================================= */

.ai-panel {

    background:
        linear-gradient(
            135deg,
            rgba(5,34,22,0.98),
            rgba(3,18,12,0.98)
        );

    border:
        1px solid
        rgba(74,222,128,0.18);

    border-radius:20px;

    padding:24px;

    margin-top:20px;

}


.factor-grid {

    display:grid;

    grid-template-columns:
        repeat(4,1fr);

    gap:10px;

}


.factor-card {

    background:
        rgba(255,255,255,0.035);

    border:
        1px solid
        rgba(255,255,255,0.07);

    border-radius:13px;

    padding:14px;

}


.factor-name {

    color:#9ca3af;

    font-size:10px;

}


.factor-value {

    color:#f0fdf4;

    font-size:19px;

    font-weight:800;

    margin-top:5px;

}


/* =========================================================
   STATUS
   ========================================================= */

.online {

    display:inline-flex;

    align-items:center;

    gap:8px;

    background:
        rgba(34,197,94,0.10);

    border:
        1px solid
        rgba(34,197,94,0.25);

    color:#4ade80;

    padding:
        7px 14px;

    border-radius:30px;

    font-size:11px;

    font-weight:700;

}


.online-dot {

    width:8px;

    height:8px;

    border-radius:50%;

    background:#22c55e;

    box-shadow:
        0 0 10px #22c55e;

    animation:
        pulse 1.5s infinite;

}


/* =========================================================
   ANIMATIONS
   ========================================================= */

@keyframes pulse {

    0%,100% {
        opacity:1;
        transform:scale(1);
    }

    50% {
        opacity:.4;
        transform:scale(.7);
    }

}


@keyframes tnPulse {

    0%,100% {
        opacity:.20;
        transform:
            translate(-50%,-50%)
            rotate(8deg)
            scale(.96);
    }

    50% {
        opacity:.40;
        transform:
            translate(-50%,-50%)
            rotate(8deg)
            scale(1.03);
    }

}


@keyframes scan {

    0% {
        transform:
            translate(-50%,-50%)
            scale(.25);

        opacity:0;
    }

    25% {
        opacity:.35;
    }

    100% {
        transform:
            translate(-50%,-50%)
            scale(1.5);

        opacity:0;
    }

}


@keyframes satelliteOne {

    0% {
        transform:
            translate(0,0)
            rotate(0deg);
    }

    50% {
        transform:
            translate(240px,100px)
            rotate(180deg);
    }

    100% {
        transform:
            translate(0,0)
            rotate(360deg);
    }

}


@keyframes satelliteTwo {

    0% {
        transform:
            translate(0,0);
    }

    50% {
        transform:
            translate(-230px,150px)
            rotate(180deg);
    }

    100% {
        transform:
            translate(0,0);
    }

}


@keyframes satelliteThree {

    0% {
        transform:
            translate(0,0);
    }

    50% {
        transform:
            translate(-180px,-130px)
            rotate(180deg);
    }

    100% {
        transform:
            translate(0,0);
    }

}


@keyframes float1 {

    0%,100% {
        transform:
            translateY(0);
    }

    50% {
        transform:
            translateY(-30px);
    }

}


@keyframes float2 {

    0%,100% {
        transform:
            translate(0,0);
    }

    50% {
        transform:
            translate(30px,-20px);
    }

}


@keyframes float3 {

    0%,100% {
        transform:
            translate(0,0);
    }

    50% {
        transform:
            translate(-25px,25px);
    }

}


/* =========================================================
   DATAFRAME
   ========================================================= */

div[data-testid="stDataFrame"] {

    border-radius:16px;

    overflow:hidden;

}


/* =========================================================
   MOBILE
   ========================================================= */

@media(max-width:900px) {

    .eko-name {

        font-size:55px;

    }

    .factor-grid {

        grid-template-columns:
            repeat(2,1fr);

    }

}


.animation-unified {
    position:relative;
    min-height:560px;
    overflow:hidden;
    border-radius:30px;
    background:
        radial-gradient(circle at 50% 42%, rgba(34,197,94,.18), transparent 30%),
        linear-gradient(135deg,#02150c 0%,#06351f 48%,#02130b 100%);
    border:1px solid rgba(134,239,172,.24);
    box-shadow:0 25px 80px rgba(0,0,0,.42);
}


.eko-single-scene {
    position:relative;
    width:100%;
    min-height:560px;
    display:flex;
    align-items:center;
    justify-content:center;
    overflow:hidden;
    border-radius:0;
    background:
        radial-gradient(circle at 50% 45%, rgba(74,222,128,.16), transparent 30%),
        linear-gradient(135deg,#01130a,#06351f 52%,#011109);
    border:none;
}
.eko-title {
    position:absolute;
    top:34px;
    left:0;
    right:0;
    text-align:center;
    z-index:20;
}
.eko-title-main {
    font-size:68px;
    line-height:1;
    font-weight:950;
    letter-spacing:14px;
    color:#f0fdf4;
    text-shadow:
        0 0 12px rgba(134,239,172,.55),
        0 0 40px rgba(34,197,94,.35);
    animation:ekoGlow 2.8s ease-in-out infinite;
}
.eko-title-sub {
    margin-top:9px;
    color:#a7f3d0;
    font-size:12px;
    font-weight:800;
    letter-spacing:3px;
}
.tn-visual {
    position:relative;
    width:440px;
    height:440px;
    margin-top:35px;
}
.tn-silhouette {
    position:absolute;
    inset:70px 90px 55px 90px;
    background:
        radial-gradient(circle at 48% 42%, #4ade80 0 3%, transparent 3.5%),
        radial-gradient(circle at 62% 55%, #22c55e 0 2.5%, transparent 3%),
        radial-gradient(circle at 42% 67%, #86efac 0 2%, transparent 2.5%),
        linear-gradient(145deg,#34d399,#047857 55%,#064e3b);
    clip-path:polygon(
        35% 0%, 52% 7%, 70% 5%, 86% 20%, 91% 38%,
        100% 50%, 89% 64%, 84% 82%, 68% 76%, 56% 100%,
        42% 84%, 25% 78%, 18% 61%, 6% 53%, 18% 38%,
        11% 23%
    );
    filter:drop-shadow(0 0 28px rgba(74,222,128,.45));
    animation:tnPulse 4s ease-in-out infinite;
}
.tn-outline {
    position:absolute;
    inset:58px 78px 43px 78px;
    clip-path:polygon(
        35% 0%, 52% 7%, 70% 5%, 86% 20%, 91% 38%,
        100% 50%, 89% 64%, 84% 82%, 68% 76%, 56% 100%,
        42% 84%, 25% 78%, 18% 61%, 6% 53%, 18% 38%,
        11% 23%
    );
    background:rgba(167,243,208,.8);
    z-index:-1;
}
.tn-scanline {
    position:absolute;
    left:13%;
    right:13%;
    height:3px;
    top:22%;
    background:linear-gradient(90deg,transparent,#67e8f9,#fff,#67e8f9,transparent);
    box-shadow:0 0 18px #22d3ee;
    animation:tnScan 3.2s linear infinite;
    z-index:8;
}
.tn-ring {
    position:absolute;
    inset:25px;
    border:1px solid rgba(56,189,248,.30);
    border-radius:50%;
    transform:scaleX(1.3) rotate(-16deg);
    animation:ringPulse 3s ease-in-out infinite;
}
.tn-ring.two {
    inset:65px;
    animation-delay:1.1s;
}
.eko-satellite {
    position:absolute;
    width:86px;
    height:38px;
    left:50%;
    top:50%;
    z-index:15;
    animation:orbitTamilNadu 8s linear infinite;
}
.eko-sat-body {
    position:absolute;
    width:24px;
    height:18px;
    left:31px;
    top:10px;
    border-radius:4px;
    background:linear-gradient(135deg,#f8fafc,#64748b);
    box-shadow:0 0 14px rgba(255,255,255,.55);
}
.eko-solar {
    position:absolute;
    top:12px;
    width:28px;
    height:14px;
    border:1px solid #38bdf8;
    background:linear-gradient(90deg,#0ea5e9,#172554);
}
.eko-solar.left { left:0; }
.eko-solar.right { right:0; }
.eko-signal {
    position:absolute;
    left:50%;
    top:50%;
    width:230px;
    height:230px;
    margin:-115px;
    border:1px solid rgba(56,189,248,.24);
    border-radius:50%;
    animation:signalWave 3s ease-out infinite;
}
.eko-signal.two { animation-delay:1.5s; }
.eko-point {
    position:absolute;
    width:9px;
    height:9px;
    border-radius:50%;
    background:#d1fae5;
    box-shadow:0 0 18px #4ade80;
    z-index:10;
    animation:pointPulse 1.8s infinite;
}
.eko-point.p1 { left:39%; top:36%; }
.eko-point.p2 { left:58%; top:48%; animation-delay:.45s; }
.eko-point.p3 { left:47%; top:65%; animation-delay:.9s; }
.eko-point.p4 { left:66%; top:31%; animation-delay:1.25s; }
@keyframes ekoGlow {
    0%,100% { transform:scale(1); text-shadow:0 0 12px rgba(134,239,172,.45),0 0 40px rgba(34,197,94,.25); }
    50% { transform:scale(1.025); text-shadow:0 0 20px rgba(134,239,172,.75),0 0 55px rgba(34,197,94,.45); }
}
@keyframes tnPulse {
    0%,100% { transform:scale(1); filter:brightness(.95) drop-shadow(0 0 24px rgba(74,222,128,.35)); }
    50% { transform:scale(1.035); filter:brightness(1.18) drop-shadow(0 0 42px rgba(74,222,128,.6)); }
}
@keyframes tnScan {
    0% { top:20%; opacity:0; }
    15% { opacity:1; }
    85% { opacity:1; }
    100% { top:82%; opacity:0; }
}
@keyframes ringPulse {
    0%,100% { opacity:.35; transform:scaleX(1.3) rotate(-16deg) scale(1); }
    50% { opacity:.8; transform:scaleX(1.3) rotate(-16deg) scale(1.05); }
}
@keyframes orbitTamilNadu {
    from { transform:rotate(0deg) translateX(205px) rotate(0deg); }
    to { transform:rotate(360deg) translateX(205px) rotate(-360deg); }
}
@keyframes signalWave {
    0% { transform:scale(.25); opacity:0; }
    25% { opacity:.75; }
    100% { transform:scale(1.45); opacity:0; }
}
@keyframes pointPulse {
    0%,100% { transform:scale(.65); opacity:.5; }
    50% { transform:scale(1.55); opacity:1; }
}
@media(max-width:800px) {
    .eko-title-main { font-size:48px; letter-spacing:8px; }
    .tn-visual { transform:scale(.78); }
    .eko-single-scene { min-height:520px; }
}


/* EKO HOME — SINGLE CONTINUOUS ANIMATION SCENE */
.eko-single-scene,
.animation-unified,
.animation-grid {
    border: none !important;
    border-radius: 0 !important;
    box-shadow: none !important;
    background: transparent !important;
}
.eko-single-scene {
    min-height: 560px;
    width: 100%;
    position: relative;
    overflow: hidden;
}


/* ============================================================
   EKO — SINGLE SATELLITE HOME HERO
   ============================================================ */


/* ============================================================
   EKO CINEMATIC HOME — SINGLE ANIMATED SCENE
   ============================================================ */


/* ============================================================
   EKO HOME — REFERENCE-STYLE SINGLE HERO
   IMPORTANT: no district/year/button is inside this animation.
   ============================================================ */

.eko-reference-hero {
    position:relative;
    width:100%;
    height:720px;
    overflow:hidden;
    border:1px solid rgba(74,222,128,.14);
    border-radius:30px;
    background:
        radial-gradient(circle at 50% 35%, rgba(18,70,44,.22), transparent 35%),
        linear-gradient(180deg,#01070b 0%,#020b0b 54%,#010706 100%);
    box-shadow:
        inset 0 0 110px rgba(34,197,94,.045),
        0 25px 80px rgba(0,0,0,.45);
}

/* Deep-space background */
.space-stars {
    position:absolute;
    inset:-20%;
    opacity:.65;
    pointer-events:none;
    background-image:
        radial-gradient(circle, rgba(255,255,255,.85) 0 1px, transparent 1.5px),
        radial-gradient(circle, rgba(134,239,172,.65) 0 1px, transparent 1.5px),
        radial-gradient(circle, rgba(255,255,255,.45) 0 1px, transparent 1.5px);
    background-size:83px 91px,137px 123px,211px 179px;
    animation:spaceDrift 28s linear infinite;
}

.stars-b {
    opacity:.38;
    transform:scale(1.2);
    animation-duration:40s;
}

.stars-c {
    opacity:.22;
    transform:scale(1.45);
    animation-duration:55s;
}

/* Earth horizon at bottom, like the reference */
.earth-horizon {
    position:absolute;
    left:-12%;
    right:-12%;
    bottom:-315px;
    height:440px;
    border-radius:50% 50% 0 0;
    background:
        radial-gradient(
            ellipse at 50% 0%,
            rgba(20,50,60,.95) 0%,
            rgba(5,20,25,.98) 38%,
            #010608 72%
        );
    border-top:3px solid rgba(125,211,252,.55);
    box-shadow:
        0 -12px 38px rgba(56,189,248,.18),
        0 -2px 8px rgba(255,255,255,.20);
    transform:perspective(600px) rotateX(12deg);
}

.earth-horizon::before {
    content:"";
    position:absolute;
    left:10%;
    right:10%;
    top:20px;
    height:170px;
    border-radius:50%;
    background:
        radial-gradient(circle at 20% 45%, rgba(74,222,128,.20), transparent 2%),
        radial-gradient(circle at 36% 60%, rgba(74,222,128,.14), transparent 2%),
        radial-gradient(circle at 70% 35%, rgba(56,189,248,.14), transparent 2%),
        radial-gradient(circle at 82% 65%, rgba(74,222,128,.15), transparent 2%);
    opacity:.65;
}

/* Tamil Nadu central visual */
.tn-hero-map {
    position:absolute;
    left:50%;
    top:46%;
    width:650px;
    height:430px;
    transform:translate(-50%,-50%);
    z-index:5;
    filter:drop-shadow(0 0 28px rgba(34,197,94,.18));
}

.tn-hero-map::before {
    content:"";
    position:absolute;
    left:50%;
    top:50%;
    width:430px;
    height:300px;
    transform:translate(-50%,-50%) rotate(-7deg);
    clip-path:polygon(
        43% 0%,55% 5%,64% 14%,70% 26%,84% 34%,
        79% 46%,94% 58%,86% 69%,81% 82%,69% 76%,
        59% 98%,48% 88%,38% 100%,28% 84%,18% 78%,
        16% 65%,7% 57%,14% 47%,8% 37%,20% 28%,
        23% 16%,34% 9%
    );
    background:
        radial-gradient(circle at 48% 45%, rgba(187,247,208,.32), transparent 2%),
        radial-gradient(circle at 32% 60%, rgba(74,222,128,.28), transparent 3%),
        radial-gradient(circle at 68% 55%, rgba(74,222,128,.24), transparent 3%),
        linear-gradient(145deg,#0b301e,#164f2d 46%,#063b27);
    box-shadow:
        0 0 40px rgba(34,197,94,.28),
        inset 0 0 45px rgba(134,239,172,.10);
    animation:tnHeroBreath 4.5s ease-in-out infinite;
}

.tn-hero-glow {
    position:absolute;
    left:50%;
    top:50%;
    width:430px;
    height:300px;
    transform:translate(-50%,-50%);
    border-radius:50%;
    background:rgba(34,197,94,.12);
    filter:blur(55px);
    animation:tnGlow 4s ease-in-out infinite;
}

.tn-hero-grid {
    position:absolute;
    left:50%;
    top:50%;
    width:430px;
    height:300px;
    transform:translate(-50%,-50%);
    clip-path:polygon(
        43% 0%,55% 5%,64% 14%,70% 26%,84% 34%,
        79% 46%,94% 58%,86% 69%,81% 82%,69% 76%,
        59% 98%,48% 88%,38% 100%,28% 84%,18% 78%,
        16% 65%,7% 57%,14% 47%,8% 37%,20% 28%,
        23% 16%,34% 9%
    );
    background:
        linear-gradient(rgba(167,243,208,.09) 1px, transparent 1px),
        linear-gradient(90deg, rgba(167,243,208,.09) 1px, transparent 1px);
    background-size:24px 24px;
    z-index:3;
    opacity:.7;
}

.hero-node {
    position:absolute;
    z-index:8;
    width:9px;
    height:9px;
    border-radius:50%;
    background:#b7f7c9;
    box-shadow:
        0 0 8px #4ade80,
        0 0 20px rgba(74,222,128,.7);
    animation:heroNodePulse 2s ease-in-out infinite;
}

.hn1 { left:27%; top:37%; }
.hn2 { left:39%; top:53%; animation-delay:.35s; }
.hn3 { left:57%; top:34%; animation-delay:.7s; }
.hn4 { left:67%; top:49%; animation-delay:1.05s; }
.hn5 { left:48%; top:68%; animation-delay:1.4s; }
.hn6 { left:34%; top:69%; animation-delay:1.75s; }
.hn7 { left:73%; top:64%; animation-delay:2.1s; }

/* Satellite at top-right */
.satellite-hero {
    position:absolute;
    z-index:15;
    right:16%;
    top:52px;
    width:190px;
    height:110px;
    transform:rotate(11deg);
    animation:satelliteFloat 6s ease-in-out infinite;
}

.sat-body {
    position:absolute;
    left:70px;
    top:28px;
    width:58px;
    height:43px;
    border-radius:12px 12px 16px 16px;
    background:
        linear-gradient(145deg,#f8fafc,#94a3b8 45%,#334155);
    box-shadow:
        0 0 15px rgba(255,255,255,.42),
        0 0 32px rgba(56,189,248,.18);
}

.sat-dish {
    position:absolute;
    left:81px;
    top:17px;
    width:31px;
    height:31px;
    border-radius:50%;
    border:4px solid #cbd5e1;
    border-bottom-color:#64748b;
    transform:rotate(-25deg);
    box-shadow:0 0 10px rgba(255,255,255,.25);
}

.sat-wing {
    position:absolute;
    top:40px;
    width:67px;
    height:34px;
    border:1px solid rgba(96,165,250,.9);
    background:
        linear-gradient(90deg,rgba(30,64,175,.95),rgba(15,23,42,.95)),
        repeating-linear-gradient(
            90deg,
            transparent 0 11px,
            rgba(125,211,252,.35) 11px 12px
        );
    box-shadow:0 0 12px rgba(59,130,246,.28);
}

.sat-wing-left { left:0; }
.sat-wing-right { right:0; }

.sat-light {
    position:absolute;
    left:99px;
    top:68px;
    width:8px;
    height:8px;
    border-radius:50%;
    background:#86efac;
    box-shadow:0 0 18px #4ade80;
    animation:heroNodePulse 1.6s infinite;
}

.sat-scan {
    position:absolute;
    left:105px;
    top:70px;
    width:210px;
    height:155px;
    clip-path:polygon(50% 0,100% 100%,0 100%);
    background:linear-gradient(
        to bottom,
        rgba(74,222,128,.25),
        rgba(74,222,128,.015)
    );
    transform-origin:top center;
    animation:satelliteScan 3.2s ease-in-out infinite;
}

/* Orbit lines */
.hero-orbit {
    position:absolute;
    left:50%;
    top:46%;
    border:1px solid rgba(134,239,172,.32);
    border-radius:50%;
    z-index:3;
}

.orbit-one {
    width:900px;
    height:330px;
    margin:-165px -450px;
    transform:rotate(-13deg);
}

.orbit-two {
    width:760px;
    height:280px;
    margin:-140px -380px;
    transform:rotate(21deg);
    border-color:rgba(56,189,248,.18);
}

/* Radar rings */
.hero-radar {
    position:absolute;
    left:50%;
    top:47%;
    width:260px;
    height:260px;
    margin:-130px;
    border:1px solid rgba(74,222,128,.24);
    border-radius:50%;
    z-index:7;
    animation:radarHero 4.5s ease-out infinite;
}

.radar-a { animation-delay:0s; }
.radar-b { animation-delay:1.5s; }
.radar-c { animation-delay:3s; }

/* EKO exactly in the center of the hero */
.eko-reference-brand {
    position:absolute;
    z-index:25;
    left:50%;
    top:49%;
    width:min(760px,90%);
    transform:translate(-50%,-50%);
    text-align:center;
    pointer-events:none;
}

.eko-reference-logo {
    font-family:"Trebuchet MS","Segoe UI",Arial,sans-serif;
    font-size:108px;
    line-height:.86;
    font-weight:900;
    letter-spacing:18px;
    padding-left:18px;
    color:#f4faf6;
    text-shadow:
        0 4px 18px rgba(0,0,0,.55),
        0 0 22px rgba(74,222,128,.13);
    animation:ekoReferenceBreath 5s ease-in-out infinite;
}

.eko-reference-dot {
    width:7px;
    height:7px;
    margin:14px auto 12px;
    border-radius:50%;
    background:#4ade80;
    box-shadow:0 0 12px #4ade80;
}

.eko-reference-name {
    color:#86efac;
    font-size:14px;
    font-weight:850;
    letter-spacing:5px;
}

.eko-reference-description {
    max-width:620px;
    margin:17px auto 0;
    color:#e2eee7;
    font-size:14px;
    line-height:1.65;
    text-shadow:0 2px 9px rgba(0,0,0,.6);
}

/* Status only — NOT a selector */
.eko-reference-status {
    position:absolute;
    z-index:30;
    bottom:28px;
    left:0;
    right:0;
    text-align:center;
    color:#86efac;
    font-size:10px;
    font-weight:800;
    letter-spacing:2px;
}

.status-pulse {
    display:inline-block;
    width:7px;
    height:7px;
    margin-right:7px;
    border-radius:50%;
    background:#4ade80;
    box-shadow:0 0 10px #4ade80;
    animation:heroStatusPulse 1.8s infinite;
}

.status-divider {
    color:#334155;
    margin:0 7px;
}

/* Animations */
@keyframes spaceDrift {
    from { transform:translate3d(0,0,0) scale(1); }
    to { transform:translate3d(-50px,25px,0) scale(1.04); }
}

@keyframes tnHeroBreath {
    0%,100% { transform:translate(-50%,-50%) rotate(-7deg) scale(.98); filter:brightness(.9); }
    50% { transform:translate(-50%,-50%) rotate(-7deg) scale(1.025); filter:brightness(1.08); }
}

@keyframes tnGlow {
    0%,100% { opacity:.45; transform:translate(-50%,-50%) scale(.88); }
    50% { opacity:.95; transform:translate(-50%,-50%) scale(1.08); }
}

@keyframes heroNodePulse {
    0%,100% { transform:scale(.65); opacity:.45; }
    50% { transform:scale(1.55); opacity:1; }
}

@keyframes satelliteFloat {
    0%,100% { transform:translate(0,0) rotate(11deg); }
    50% { transform:translate(-18px,18px) rotate(7deg); }
}

@keyframes satelliteScan {
    0%,100% { transform:rotate(-8deg); opacity:.25; }
    50% { transform:rotate(12deg); opacity:.85; }
}

@keyframes radarHero {
    0% { transform:scale(.15); opacity:0; }
    20% { opacity:.75; }
    100% { transform:scale(2.5); opacity:0; }
}

@keyframes ekoReferenceBreath {
    0%,100% {
        transform:scale(1);
        opacity:.94;
        text-shadow:
            0 4px 18px rgba(0,0,0,.55),
            0 0 20px rgba(74,222,128,.10);
    }
    50% {
        transform:scale(1.015);
        opacity:1;
        text-shadow:
            0 4px 20px rgba(0,0,0,.55),
            0 0 28px rgba(74,222,128,.19);
    }
}

@keyframes heroStatusPulse {
    0%,100% { opacity:.45; transform:scale(.8); }
    50% { opacity:1; transform:scale(1.2); }
}

@media(max-width:900px) {
    .eko-reference-hero { height:650px; }

    .tn-hero-map {
        transform:translate(-50%,-50%) scale(.72);
    }

    .satellite-hero {
        right:4%;
        top:35px;
        transform:scale(.72) rotate(10deg);
    }

    .eko-reference-logo {
        font-size:68px;
        letter-spacing:10px;
        padding-left:10px;
    }

    .eko-reference-name {
        font-size:10px;
        letter-spacing:2px;
    }

    .eko-reference-description {
        max-width:390px;
        font-size:11px;
    }

    .eko-reference-status {
        font-size:8px;
        letter-spacing:1px;
    }

    .hero-orbit {
        transform:rotate(-13deg) scale(.72);
    }
}


.comparison-summary {
    margin:24px 0 8px;
    padding:18px 22px;
    border:1px solid rgba(74,222,128,.18);
    border-radius:18px;
    background:linear-gradient(135deg,rgba(5,38,22,.72),rgba(3,20,14,.55));
    text-align:center;
}
.comparison-summary-kicker {
    color:#86efac;
    font-size:10px;
    font-weight:900;
    letter-spacing:3px;
}
.comparison-years {
    margin-top:8px;
    color:#f0fdf4;
    font-size:30px;
    font-weight:850;
}
.comparison-years b {
    color:#4ade80;
    padding:0 12px;
}
.comparison-summary-text {
    margin-top:6px;
    color:#94a3b8;
    font-size:12px;
    line-height:1.5;
}


.comparison-slider-intro {
    margin:4px 0 12px;
    padding:11px 14px;
    border-left:3px solid #4ade80;
    border-radius:8px;
    background:rgba(5,38,22,.55);
    color:#a7f3d0;
    font-size:12px;
    line-height:1.55;
}

.comparison-slider-labels {
    display:flex;
    justify-content:space-between;
    gap:12px;
    margin:7px 0 8px;
    font-size:11px;
    font-weight:850;
    letter-spacing:.7px;
}

.before-label {
    color:#86efac;
}

.after-label {
    color:#67e8f9;
    text-align:right;
}

.ndvi-slider-legend {
    display:flex;
    justify-content:center;
    flex-wrap:wrap;
    gap:16px;
    margin:7px 0 14px;
    color:#cbd5e1;
    font-size:10px;
}

.ndvi-slider-legend span {
    display:flex;
    align-items:center;
    gap:5px;
}

.ndvi-slider-legend i {
    display:inline-block;
    width:10px;
    height:10px;
    border-radius:50%;
}


.module-selector-title{margin:28px auto 14px;text-align:center;color:#86efac;font-size:11px;font-weight:900;letter-spacing:3px;}

.eko-resource-heading {
    text-align:center;
    margin:28px 0 18px;
}
.eko-resource-kicker {
    color:#86efac;
    font-size:10px;
    font-weight:900;
    letter-spacing:3px;
}
.eko-resource-title {
    color:#f0fdf4;
    font-size:26px;
    font-weight:800;
    margin-top:6px;
}
.eko-resource-subtitle {
    color:#94a3b8;
    font-size:13px;
    margin-top:5px;
}
.resource-card-caption {
    text-align:center;
    color:#94a3b8;
    font-size:12px;
    padding:0 10px 12px;
}
.selection-page-top {
    text-align:center;
    margin:12px 0 20px;
}
.selection-page-brand {
    color:#e2eee7;
    font-size:30px;
    font-weight:900;
    letter-spacing:4px;
}
.selection-page-resource {
    color:#86efac;
    font-size:18px;
    font-weight:800;
    margin-top:4px;
}
.selection-page-description {
    color:#94a3b8;
    font-size:12px;
    margin-top:5px;
}
.selection-flow-note {
    text-align:center;
    color:#94a3b8;
    font-size:11px;
    margin:18px 0;
}
.selection-flow-note span {
    color:#86efac;
    font-weight:900;
    margin:0 5px;
}
.selection-page-footer {
    text-align:center;
    color:#64748b;
    font-size:10px;
    margin-top:28px;
    padding-bottom:20px;
}


.resource-selection-image {
    width:100%;
    height:230px;
    margin:0 auto 22px;
    border-radius:22px;
    background-size:cover;
    background-position:center;
    border:1px solid rgba(134,239,172,.25);
    box-shadow:
        0 18px 50px rgba(0,0,0,.35),
        inset 0 0 70px rgba(0,0,0,.35);
    position:relative;
    overflow:hidden;
}
.resource-selection-image::after {
    content:"";
    position:absolute;
    inset:0;
    background:
        radial-gradient(
            circle at 50% 20%,
            rgba(134,239,172,.13),
            transparent 45%
        );
    pointer-events:none;
}
.resource-selection-image-label {
    position:absolute;
    left:24px;
    bottom:20px;
    z-index:2;
    display:flex;
    align-items:center;
    gap:10px;
    color:#f0fdf4;
    font-size:14px;
    letter-spacing:2px;
    text-shadow:0 2px 10px rgba(0,0,0,.7);
}
.resource-selection-image-label span {
    font-size:24px;
}


/* ============================================================
   WATER DASHBOARD
   ============================================================ */

.water-dashboard {
    border-color:rgba(96,165,250,.28) !important;
    box-shadow:0 12px 45px rgba(37,99,235,.08);
}

.priority-grid {
    display:grid;
    grid-template-columns:repeat(3,1fr);
    gap:14px;
    margin-top:16px;
}

.priority-card {
    background:linear-gradient(
        145deg,
        rgba(15,23,42,.80),
        rgba(2,12,8,.72)
    );
    border:1px solid rgba(96,165,250,.18);
    border-radius:16px;
    padding:18px;
}

.priority-label {
    color:#94a3b8;
    font-size:10px;
    font-weight:900;
    letter-spacing:1.7px;
}

.priority-value {
    color:#e0f2fe;
    font-size:25px;
    font-weight:900;
    margin-top:5px;
}

.priority-value.red {
    color:#f87171;
}

.priority-value.cyan {
    color:#67e8f9;
}

.priority-note {
    color:#64748b;
    font-size:10px;
    margin-top:5px;
}

@media (max-width: 800px) {
    .priority-grid {
        grid-template-columns:1fr;
    }
}


.water-dashboard-header {
    border-color:rgba(96,165,250,.28) !important;
    box-shadow:0 10px 40px rgba(37,99,235,.08);
}
.water-dashboard-header .dashboard-kicker {
    color:#93c5fd !important;
}
.water-dashboard-header .dashboard-title {
    text-shadow:0 0 24px rgba(96,165,250,.12);
}


/* LAND MANAGEMENT • earth/amber theme */
.land-theme {
    border:1px solid rgba(245,158,11,.42);
    box-shadow:
        0 18px 55px rgba(180,83,9,.18),
        inset 0 0 85px rgba(245,158,11,.12);
}
.land-theme .resource-selection-glow {
    background:radial-gradient(
        circle at 50% 70%,
        rgba(245,158,11,.20),
        transparent 48%
    );
}
.land-selection-header {
    border-color:rgba(245,158,11,.25) !important;
    box-shadow:0 10px 35px rgba(245,158,11,.09);
}
.land-selection-header .selection-kicker {
    color:#fbbf24 !important;
}
.st-key-land_start_analysis button {
    background:linear-gradient(
        135deg,
        #92400e,
        #d97706
    ) !important;
    border:1px solid rgba(253,230,138,.48) !important;
    box-shadow:0 8px 28px rgba(217,119,6,.20);
}
.st-key-land_start_analysis button:hover {
    box-shadow:0 12px 35px rgba(217,119,6,.30);
    transform:translateY(-1px);
}
.land-selection-header::before {
    content:"";
    display:block;
    height:3px;
    width:70px;
    border-radius:99px;
    margin:0 auto 14px;
    background:linear-gradient(90deg,#d97706,#fbbf24);
    box-shadow:0 0 16px rgba(245,158,11,.32);
}
.land-dashboard-header {
    border-color:rgba(245,158,11,.28) !important;
    box-shadow:0 10px 40px rgba(217,119,6,.08);
}
.land-dashboard-header .dashboard-kicker {
    color:#fbbf24 !important;
}
.land-dashboard-header .dashboard-title {
    text-shadow:0 0 24px rgba(245,158,11,.14);
}


/* ============================================================
   EKO MAP LEGENDS — RENDERED BELOW EVERY MAP
   ============================================================ */
.eko-map-legend-below {
    width:100%;
    box-sizing:border-box;
    margin:8px 0 20px;
    padding:12px 15px;
    border-width:1px;
    border-style:solid;
    border-radius:14px;
    background:rgba(2,8,7,.82);
    color:#e2eee7;
    font-family:Arial,sans-serif;
    font-size:11px;
    line-height:1.4;
    box-shadow:0 8px 24px rgba(0,0,0,.18);
}
.eko-map-legend-below .eko-legend-title {
    font-weight:900;
    letter-spacing:1px;
    margin-bottom:8px;
    color:#f8fafc;
}
.eko-map-legend-below .eko-legend-grid {
    display:flex;
    flex-wrap:wrap;
    gap:7px 18px;
}
.eko-map-legend-below .eko-legend-grid span {
    display:flex;
    align-items:center;
}
.eko-map-legend-below .dot {
    width:12px;
    height:12px;
    min-width:12px;
    border-radius:3px;
    display:inline-block;
    margin-right:6px;
    border:1px solid rgba(255,255,255,.20);
}

/* ============================================================
   EKO MAP LOCATION INFORMATION
   ============================================================ */
.eko-location-info {
    width:100%;
    box-sizing:border-box;
    margin:0 0 20px;
    padding:11px 14px;
    border-radius:13px;
    background:rgba(2,8,7,.72);
    border:1px solid rgba(148,163,184,.25);
    color:#cbd5e1;
    font-family:Arial,sans-serif;
}
.eko-location-title {
    color:#f8fafc;
    font-size:13px;
    font-weight:900;
    margin-bottom:7px;
}
.eko-location-meta {
    display:flex;
    flex-wrap:wrap;
    gap:6px 16px;
    font-size:11px;
}
.eko-location-meta span {
    opacity:.9;
}
.eko-location-note {
    margin-top:7px;
    font-size:10px;
    color:#94a3b8;
}


/* ============================================================
   MAP COLOR CLASSIFICATION — ALWAYS BELOW THE MAP
   ============================================================ */
.eko-map-legend-below {
    width:100%;
    box-sizing:border-box;
    margin:6px 0 24px 0;
    padding:13px 16px;
    border:1px solid rgba(148,163,184,.30);
    border-radius:14px;
    background:linear-gradient(
        135deg,
        rgba(8,14,12,.96),
        rgba(15,23,20,.90)
    );
    color:#e2eee7;
    font-family:Arial,sans-serif;
    font-size:12px;
    line-height:1.45;
}
.eko-map-legend-below .eko-legend-title {
    color:#ffffff;
    font-size:12px;
    font-weight:900;
    letter-spacing:.8px;
    margin-bottom:9px;
}
.eko-map-legend-below .eko-legend-grid {
    display:flex;
    flex-wrap:wrap;
    gap:8px 18px;
}
.eko-map-legend-below .eko-legend-grid span {
    display:flex;
    align-items:center;
    white-space:nowrap;
}
.eko-map-legend-below .dot {
    width:14px;
    height:14px;
    min-width:14px;
    border-radius:3px;
    display:inline-block;
    margin-right:7px;
    border:1px solid rgba(255,255,255,.25);
}

</style>
""",
    unsafe_allow_html=True
)


# ============================================================
# SESSION STATE
# ============================================================

if "page" not in st.session_state:
    st.session_state.page = "home"

if "module" not in st.session_state:
    st.session_state.module = "forest"

if "district" not in st.session_state:
    st.session_state.district = None

if "year" not in st.session_state:
    st.session_state.year = 2025

if "from_year" not in st.session_state:
    st.session_state.from_year = 2024

if "data" not in st.session_state:
    st.session_state.data = None

if "selected_index" not in st.session_state:
    st.session_state.selected_index = None

if "chart" not in st.session_state:
    st.session_state.chart = "📈 Vegetation Health Trend"


# ============================================================
# FALLBACK DISTRICTS
# ============================================================

FALLBACK_DISTRICTS = [
    "Ariyalur",
    "Chengalpattu",
    "Chennai",
    "Coimbatore",
    "Cuddalore",
    "Dharmapuri",
    "Dindigul",
    "Erode",
    "Kallakurichi",
    "Kancheepuram",
    "Kanniyakumari",
    "Karur",
    "Krishnagiri",
    "Madurai",
    "Mayiladuthurai",
    "Nagapattinam",
    "Namakkal",
    "Perambalur",
    "Pudukkottai",
    "Ramanathapuram",
    "Ranipet",
    "Salem",
    "Sivaganga",
    "Tenkasi",
    "Thanjavur",
    "Theni",
    "Thoothukudi",
    "Tiruchirappalli",
    "Tirunelveli",
    "Tirupathur",
    "Tiruppur",
    "Tiruvallur",
    "Tiruvannamalai",
    "Tiruvarur",
    "Vellore",
    "Viluppuram",
    "Virudhunagar",
    "Nilgiris"
]


YEARS = list(
    range(
        2016,
        2026
    )
)


# ============================================================
# GET ACTUAL EARTH ENGINE DISTRICTS
# ============================================================

@st.cache_data(ttl=3600)
def get_tamil_nadu_districts():

    if not ee_ready:
        return FALLBACK_DISTRICTS

    try:

        districts = ee.FeatureCollection(
            "FAO/GAUL/2015/level2"
        )

        tamil_nadu = districts.filter(
            ee.Filter.And(
                ee.Filter.eq(
                    "ADM0_NAME",
                    "India"
                ),
                ee.Filter.eq(
                    "ADM1_NAME",
                    "Tamil Nadu"
                )
            )
        )

        names = (
            tamil_nadu
            .aggregate_array("ADM2_NAME")
            .distinct()
            .sort()
            .getInfo()
        )

        if names:
            return names

    except Exception:
        pass

    return FALLBACK_DISTRICTS


DISTRICTS = get_tamil_nadu_districts()


# ============================================================
# EARTH ENGINE DATA
# ============================================================

@st.cache_data(
    ttl=3600,
    show_spinner=False
)
def get_earth_engine_data(
    district_name,
    from_year,
    to_year
):

    districts = ee.FeatureCollection(
        "FAO/GAUL/2015/level2"
    )

    tamil_nadu = districts.filter(
        ee.Filter.And(
            ee.Filter.eq(
                "ADM0_NAME",
                "India"
            ),
            ee.Filter.eq(
                "ADM1_NAME",
                "Tamil Nadu"
            )
        )
    )

    district = (
        tamil_nadu
        .filter(
            ee.Filter.eq(
                "ADM2_NAME",
                district_name
            )
        )
        .first()
    )

    # Make sure the district exists.
    district_info = district.getInfo()

    if district_info is None:

        raise ValueError(
            f"District '{district_name}' "
            "was not found in the Earth Engine "
            "district dataset."
        )

    region = district.geometry()


    # ========================================================
    # FOREST MASK
    # ========================================================

    worldcover = (
        ee.ImageCollection(
            "ESA/WorldCover/v200"
        )
        .first()
    )

    # ESA WorldCover class 10 = Tree Cover.
    forest_mask = (
        worldcover
        .eq(10)
        .clip(region)
    )


    # ========================================================
    # DATES
    # ========================================================

    # Existing Sentinel-2 source is intentionally unchanged.
    # Compare the selected FROM year against the selected TO year.
    start = ee.Date.fromYMD(
        to_year,
        1,
        1
    )

    end = ee.Date.fromYMD(
        to_year + 1,
        1,
        1
    )

    previous_start = ee.Date.fromYMD(
        from_year,
        1,
        1
    )

    previous_end = ee.Date.fromYMD(
        from_year + 1,
        1,
        1
    )


    # ========================================================
    # SENTINEL-2 SELECTED YEAR
    # ========================================================

    images = (
        ee.ImageCollection(
            "COPERNICUS/S2_SR_HARMONIZED"
        )
        .filterBounds(region)
        .filterDate(
            start,
            end
        )
        .filter(
            ee.Filter.lt(
                "CLOUDY_PIXEL_PERCENTAGE",
                20
            )
        )
    )


    image = (
        images
        .median()
        .clip(region)
        .updateMask(forest_mask)
    )


    ndvi = (
        image
        .normalizedDifference(
            ["B8", "B4"]
        )
        .rename("NDVI")
        .updateMask(forest_mask)
    )


    # ========================================================
    # PREVIOUS YEAR NDVI
    # ========================================================

    previous_images = (
        ee.ImageCollection(
            "COPERNICUS/S2_SR_HARMONIZED"
        )
        .filterBounds(region)
        .filterDate(
            previous_start,
            previous_end
        )
        .filter(
            ee.Filter.lt(
                "CLOUDY_PIXEL_PERCENTAGE",
                20
            )
        )
    )


    previous_image = (
        previous_images
        .median()
        .clip(region)
        .updateMask(forest_mask)
    )


    previous_ndvi = (
        previous_image
        .normalizedDifference(
            ["B8", "B4"]
        )
        .rename("Previous_NDVI")
        .updateMask(forest_mask)
    )


    # ========================================================
    # NDVI CHANGE
    # ========================================================

    ndvi_change = (
        ndvi
        .subtract(previous_ndvi)
        .rename("NDVI_Change")
        .updateMask(forest_mask)
    )


    # ========================================================
    # RAINFALL
    # ========================================================

    rainfall = (
        ee.ImageCollection(
            "UCSB-CHG/CHIRPS/DAILY"
        )
        .filterBounds(region)
        .filterDate(
            start,
            end
        )
        .select("precipitation")
        .sum()
        .rename("Rainfall")
        .updateMask(forest_mask)
    )


    # ========================================================
    # ELEVATION
    # ========================================================

    elevation = (
        ee.Image(
            "NASA/NASADEM_HGT/001"
        )
        .select("elevation")
        .rename("Elevation")
        .clip(region)
        .updateMask(forest_mask)
    )


    # ========================================================
    # SLOPE
    # ========================================================

    slope = (
        ee.Terrain
        .slope(elevation)
        .rename("Slope")
        .updateMask(forest_mask)
    )


    # ========================================================
    # HANSEN FOREST LOSS
    # ========================================================

    gfc = (
        ee.Image(
            "UMD/hansen/"
            "global_forest_change_2025_v1_13"
        )
        .clip(region)
    )


    loss_year = to_year - 2000


    forest_loss = (
        gfc
        .select("lossyear")
        .eq(loss_year)
        .rename("Forest_Loss")
        .updateMask(forest_mask)
    )


    # ========================================================
    # COMBINE FEATURES
    # ========================================================

    feature_image = (
        ee.Image.cat(
            [
                ndvi,
                previous_ndvi,
                ndvi_change,
                rainfall,
                elevation,
                slope,
                forest_loss
            ]
        )
        .updateMask(forest_mask)
    )


 # ========================================================
    # SAMPLE FOREST PIXELS
    # ========================================================

    # More points for a denser district-level analysis.
    # The forest mask is already applied to feature_image, so only
    # forest pixels are sampled.
    samples = feature_image.sample(
        region=region,
        scale=30,
        numPixels=12000,
        seed=42,
        geometries=True,
        tileScale=8
    )

    # ========================================================
    # ADD LATITUDE + LONGITUDE
    # ========================================================

    def add_coordinates(feature):
        coordinates = feature.geometry().coordinates()
        return feature.set({
            "Latitude": coordinates.get(1),
            "Longitude": coordinates.get(0)
        })

    samples = samples.map(add_coordinates)

    # ========================================================
    # EARTH ENGINE -> PANDAS
    # ========================================================

    result = ee.data.computeFeatures({
        "expression": samples,
        "fileFormat": "PANDAS_DATAFRAME"
    })

    if result is None:
        return pd.DataFrame()

    data = pd.DataFrame(result)

    data["Latitude"] = pd.to_numeric(
        data["Latitude"], errors="coerce"
    )
    data["Longitude"] = pd.to_numeric(
        data["Longitude"], errors="coerce"
    )

    data = data.rename(columns={
        "NDVI": f"NDVI_{to_year}",
        "Previous_NDVI": f"NDVI_{from_year}",
        "NDVI_Change": f"NDVI_Change_{from_year}_{to_year}",
        "Rainfall": f"Rainfall_{to_year}",
        "Forest_Loss": f"Forest_Loss_{to_year}"
    })

    required = [
        "Latitude", "Longitude",
        f"NDVI_{to_year}",
        f"NDVI_Change_{from_year}_{to_year}",
        f"Rainfall_{to_year}",
        "Elevation", "Slope"
    ]

    data = data.dropna(subset=required).reset_index(drop=True)

    return data


# ============================================================
# MULTI-YEAR NDVI + REAL RASTER COMPARISON HELPERS
# ============================================================

class FixedSideBySideLayers(folium.plugins.SideBySideLayers):
    """
    Fixed Folium side-by-side plugin for Streamlit's folium_static renderer.
    The official Folium plugin is documented as a draggable split control;
    this explicit JS URL avoids the missing L.control.sideBySide issue in
    some Folium/Streamlit combinations.
    """
    default_js = [
        (
            "leaflet.sidebyside",
            "https://cdn.jsdelivr.net/gh/digidem/leaflet-side-by-side@2.0.0/leaflet-side-by-side.min.js",
        )
    ]


def get_district_region(district_name):
    """Return the Tamil Nadu district geometry using the shared robust lookup."""
    return _get_tn_district_feature(district_name).geometry()


def get_year_ndvi_image(region, year):
    """Create the same forest-masked Sentinel-2 NDVI used by EKO."""
    worldcover = (
        ee.ImageCollection("ESA/WorldCover/v200")
        .first()
    )

    forest_mask = (
        worldcover
        .eq(10)
        .clip(region)
    )

    start = ee.Date.fromYMD(year, 1, 1)
    end = ee.Date.fromYMD(year + 1, 1, 1)

    images = (
        ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        .filterBounds(region)
        .filterDate(start, end)
        .filter(
            ee.Filter.lt(
                "CLOUDY_PIXEL_PERCENTAGE",
                20
            )
        )
    )

    image = (
        images
        .median()
        .clip(region)
    )

    ndvi = (
        image
        .normalizedDifference(["B8", "B4"])
        .rename("NDVI")
        .updateMask(forest_mask)
    )

    return ndvi


def get_yearly_ndvi_trend(district_name, from_year, to_year):
    """
    Calculate a real mean forest NDVI value for EVERY year in the selected
    interval using the existing Sentinel-2 + WorldCover sources.
    """
    region = get_district_region(district_name)

    records = []

    for y in range(int(from_year), int(to_year) + 1):

        ndvi = get_year_ndvi_image(region, y)

        stats = ndvi.reduceRegion(
            reducer=ee.Reducer.mean(),
            geometry=region,
            scale=30,
            maxPixels=1e9,
            bestEffort=True
        ).getInfo()

        value = stats.get("NDVI") if stats else None

        if value is not None:
            records.append({
                "Year": int(y),
                "NDVI": float(value)
            })

    return pd.DataFrame(records)


def create_real_ndvi_side_by_side_map(
    district_name,
    from_year,
    to_year
):
    """
    Create a true raster NDVI Before/After map.
    Left = From Year, Right = To Year.
    Uses the same Sentinel-2 and WorldCover sources as the EKO analysis.
    """
    region = get_district_region(district_name)

    before_ndvi = get_year_ndvi_image(
        region,
        int(from_year)
    )

    after_ndvi = get_year_ndvi_image(
        region,
        int(to_year)
    )

    visualization = {
        "min": -0.2,
        "max": 0.8,
        "palette": [
            "8b0000",
            "ef4444",
            "f59e0b",
            "eab308",
            "84cc16",
            "15803d"
        ]
    }

    before_map = before_ndvi.getMapId(
        visualization
    )

    after_map = after_ndvi.getMapId(
        visualization
    )

    before_url = (
        before_map["tile_fetcher"].url_format
    )

    after_url = (
        after_map["tile_fetcher"].url_format
    )

    # Use district centroid for the initial view.
    centroid = region.centroid().coordinates().getInfo()

    center = [
        float(centroid[1]),
        float(centroid[0])
    ]

    m = folium.Map(
        location=center,
        zoom_start=10,
        control_scale=True,
        scrollWheelZoom=True,
        prefer_canvas=True
    )

    left_layer = folium.TileLayer(
        tiles=before_url,
        attr="Google Earth Engine • Sentinel-2",
        name=f"{from_year} NDVI",
        overlay=True,
        control=False,
        show=True
    ).add_to(m)

    right_layer = folium.TileLayer(
        tiles=after_url,
        attr="Google Earth Engine • Sentinel-2",
        name=f"{to_year} NDVI",
        overlay=True,
        control=False,
        show=True
    ).add_to(m)

    # This is the actual draggable divider.
    FixedSideBySideLayers(
        left_layer,
        right_layer
    ).add_to(m)

    # Add a small fixed legend.
    legend = f"""
    <div style="
        position: fixed;
        z-index:9999;
        left:50%;
        bottom:18px;
        transform:translateX(-50%);
        background:rgba(2,12,8,.92);
        border:1px solid rgba(134,239,172,.35);
        border-radius:12px;
        padding:8px 14px;
        color:#e2eee7;
        font-family:Arial,sans-serif;
        font-size:12px;
        box-shadow:0 4px 18px rgba(0,0,0,.35);
        white-space:nowrap;
    ">
        <b style="color:#86efac;">◀ {from_year} BEFORE</b>
        &nbsp;&nbsp;|&nbsp;&nbsp;
        <b style="color:#67e8f9;">{to_year} AFTER ▶</b>
        &nbsp;&nbsp;•&nbsp;&nbsp;
        NDVI
    </div>
    """

    m.get_root().html.add_child(
        folium.Element(legend)
    )

    return m


# ============================================================
# WATER MANAGEMENT MODULE
# ============================================================

WATER_THRESHOLD = 0.50


def _get_tn_district_feature(district_name):
    """Find a Tamil Nadu GAUL district robustly, including name variants."""
    districts = ee.FeatureCollection("FAO/GAUL/2015/level2")

    tamil_nadu = districts.filter(
        ee.Filter.And(
            ee.Filter.eq("ADM0_NAME", "India"),
            ee.Filter.eq("ADM1_NAME", "Tamil Nadu")
        )
    )

    # First try the exact name used by the UI.
    exact = tamil_nadu.filter(
        ee.Filter.eq("ADM2_NAME", district_name)
    ).first()

    exact_info = exact.getInfo()
    if exact_info is not None:
        return exact

    # Fallback: compare normalized names client-side. This handles minor
    # naming differences between the UI list and the GAUL boundary dataset.
    names = tamil_nadu.aggregate_array("ADM2_NAME").distinct().getInfo() or []

    def normalize(value):
        return "".join(
            ch.lower() for ch in str(value)
            if ch.isalnum()
        )

    wanted = normalize(district_name)
    aliases = {
        "ariyalur": {"ariyalur"},
        "chengalpattu": {"chengalpattu", "chengalpet"},
        "kallakurichi": {"kallakurichi", "kallakurichy"},
        "mayiladuthurai": {"mayiladuthurai", "mayavaram"},
        "tiruvallur": {"tiruvallur", "thiruvallur"},
        "tiruchirappalli": {"tiruchirappalli", "trichy"},
        "tirunelveli": {"tirunelveli", "tinnevelly"},
        "tiruppur": {"tiruppur", "tirupur"},
        "thoothukudi": {"thoothukudi", "tuticorin"},
        "kanniyakumari": {"kanniyakumari", "kanyakumari"},
    }

    accepted = aliases.get(wanted, {wanted})
    matched = next(
        (name for name in names if normalize(name) in accepted),
        None
    )

    if matched is None:
        raise ValueError(
            f"District '{district_name}' was not found in the Tamil Nadu boundary dataset."
        )

    return tamil_nadu.filter(
        ee.Filter.eq("ADM2_NAME", matched)
    ).first()


def get_water_region(district_name):
    """Return the Tamil Nadu district geometry used by EKO."""
    return _get_tn_district_feature(district_name).geometry()


def get_water_probability_image(region, year):
    start = ee.Date.fromYMD(int(year), 1, 1)
    end = ee.Date.fromYMD(int(year) + 1, 1, 1)

    return (
        ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1")
        .filterBounds(region)
        .filterDate(start, end)
        .select("water")
        .mean()
        .clip(region)
        .rename("Water_Probability")
    )


def get_water_mask_image(region, year, threshold=0.50):
    return (
        get_water_probability_image(region, year)
        .gte(threshold)
        .selfMask()
        .rename("Water")
    )


def _water_area_feature(region, year):
    """
    Server-side feature for one year.
    No getInfo() happens inside the year loop.
    """
    image = get_water_mask_image(region, year)

    area = (
        image
        .multiply(ee.Image.pixelArea())
        .divide(1e6)
        .reduceRegion(
            reducer=ee.Reducer.sum(),
            geometry=region,
            scale=30,
            maxPixels=1e9,
            bestEffort=True,
            tileScale=4
        )
        .get("Water")
    )

    return ee.Feature(
        None,
        {
            "Year": int(year),
            "Water_Area_km2": ee.Number(
                ee.Algorithms.If(
                    area,
                    area,
                    0
                )
            )
        }
    )


@st.cache_data(ttl=1800, show_spinner=False)
def get_water_yearly_trend(district_name, from_year, to_year):
    """
    Calculate ALL annual water areas in one Earth Engine request.
    """
    region = get_water_region(district_name)

    years = list(
        range(
            int(from_year),
            int(to_year) + 1
        )
    )

    features = ee.FeatureCollection([
        _water_area_feature(region, year)
        for year in years
    ])

    rows = features.getInfo().get("features", [])

    records = []

    for feature in rows:
        props = feature.get("properties", {})

        records.append({
            "Year": int(props.get("Year")),
            "Water_Area_km2": float(
                props.get("Water_Area_km2", 0)
            )
        })

    return pd.DataFrame(records)


def _rainfall_feature(region, year):
    """
    Server-side annual CHIRPS rainfall feature.
    """
    rainfall = (
        ee.ImageCollection(
            "UCSB-CHG/CHIRPS/DAILY"
        )
        .filterBounds(region)
        .filterDate(
            ee.Date.fromYMD(int(year), 1, 1),
            ee.Date.fromYMD(int(year) + 1, 1, 1)
        )
        .select("precipitation")
        .sum()
        .clip(region)
    )

    value = (
        rainfall
        .reduceRegion(
            reducer=ee.Reducer.mean(),
            geometry=region,
            scale=5000,
            maxPixels=1e9,
            bestEffort=True,
            tileScale=4
        )
        .get("precipitation")
    )

    return ee.Feature(
        None,
        {
            "Year": int(year),
            "Rainfall_mm": ee.Number(
                ee.Algorithms.If(
                    value,
                    value,
                    0
                )
            )
        }
    )


@st.cache_data(ttl=1800, show_spinner=False)
def get_water_rainfall_yearly(
    district_name,
    from_year,
    to_year
):
    """
    Calculate all annual rainfall values in one Earth Engine request.
    """
    region = get_water_region(district_name)

    years = list(
        range(
            int(from_year),
            int(to_year) + 1
        )
    )

    features = ee.FeatureCollection([
        _rainfall_feature(region, year)
        for year in years
    ])

    rows = features.getInfo().get("features", [])

    records = []

    for feature in rows:
        props = feature.get("properties", {})

        records.append({
            "Year": int(props.get("Year")),
            "Rainfall_mm": float(
                props.get("Rainfall_mm", 0)
            )
        })

    return pd.DataFrame(records)


@st.cache_data(ttl=1800, show_spinner=False)
def get_water_summary(
    district_name,
    from_year,
    to_year
):
    yearly = get_water_yearly_trend(
        district_name,
        from_year,
        to_year
    )

    if yearly.empty:
        return yearly, 0.0, 0.0, 0.0

    start = float(
        yearly.iloc[0]["Water_Area_km2"]
    )

    end = float(
        yearly.iloc[-1]["Water_Area_km2"]
    )

    change = end - start

    pct = (
        change / start * 100
        if start
        else 0.0
    )

    return (
        yearly,
        start,
        end,
        pct
    )


def get_water_change_image(
    region,
    from_year,
    to_year
):
    """
    Pixel-level change:
      +1 = gained water
       0 = stable
      -1 = lost water
    """
    before = get_water_mask_image(
        region,
        from_year
    ).unmask(0)

    after = get_water_mask_image(
        region,
        to_year
    ).unmask(0)

    return (
        after
        .subtract(before)
        .rename("Water_Change")
        .clip(region)
    )


def create_water_change_map(
    district_name,
    from_year,
    to_year
):
    """
    Real water gain/loss map.
    """
    region = get_water_region(
        district_name
    )

    change = get_water_change_image(
        region,
        from_year,
        to_year
    )

    visualization = {
        "min": -1,
        "max": 1,
        "palette": [
            "ef4444",  # lost
            "64748b",  # stable
            "38bdf8"   # gained
        ]
    }

    map_data = change.getMapId(
        visualization
    )

    center = (
        region
        .centroid()
        .coordinates()
        .getInfo()
    )

    m = folium.Map(
        location=[
            float(center[1]),
            float(center[0])
        ],
        zoom_start=10,
        control_scale=True,
        scrollWheelZoom=True
    )

    folium.TileLayer(
        tiles=map_data[
            "tile_fetcher"
        ].url_format,
        attr=(
            "Google Earth Engine • "
            "Dynamic World"
        ),
        name="Water Change",
        overlay=True,
        control=False
    ).add_to(m)

    legend = f"""
    <div style="
        position:fixed;
        z-index:9999;
        left:50%;
        bottom:18px;
        transform:translateX(-50%);
        background:rgba(2,12,8,.94);
        border:1px solid rgba(96,165,250,.4);
        border-radius:12px;
        padding:10px 15px;
        color:#e2eee7;
        font-family:Arial;
        font-size:12px;
    ">
        <b style="color:#f87171;">🔴 Water lost</b>
        &nbsp; | &nbsp;
        <b style="color:#94a3b8;">⚪ Stable</b>
        &nbsp; | &nbsp;
        <b style="color:#38bdf8;">🔵 Water gained</b>
        <br>
        <span style="opacity:.8;">
            {from_year} → {to_year}
        </span>
    </div>
    """

    m.get_root().html.add_child(
        folium.Element(legend)
    )

    water_legend(m, 'change')
    add_map_orientation(m, district_name, region, f"Water change • {from_year} → {to_year}")
    return m


def get_monthly_water_persistence(
    region,
    year
):
    """
    Build one image from 12 monthly Dynamic World water
    probabilities. The result is the fraction of months
    classified as water (0.0–1.0).

    This is intentionally computed as ONE Earth Engine
    image operation rather than calling getInfo() 12 times.
    """
    start = ee.Date.fromYMD(
        int(year),
        1,
        1
    )

    collection = (
        ee.ImageCollection(
            "GOOGLE/DYNAMICWORLD/V1"
        )
        .filterBounds(region)
        .filterDate(
            start,
            start.advance(1, "year")
        )
        .select("water")
    )

    monthly_water = (
        collection
        .map(
            lambda image:
            image.gte(0.50)
        )
        .mean()
        .clip(region)
        .rename("Water_Persistence")
    )

    return monthly_water


def get_permanent_seasonal_stats(
    district_name,
    year
):
    """
    Permanent water:
        >= 10 of 12 months detected.

    Seasonal water:
        1–9 of 12 months detected.

    No-water pixels are excluded.
    """
    region = get_water_region(
        district_name
    )

    persistence = get_monthly_water_persistence(
        region,
        year
    )

    permanent = (
        persistence
        .gte(10 / 12)
        .selfMask()
        .rename("Permanent_Water")
    )

    seasonal = (
        persistence
        .gt(0)
        .And(
            persistence.lt(10 / 12)
        )
        .selfMask()
        .rename("Seasonal_Water")
    )

    def area(image, band):
        result = (
            image
            .multiply(
                ee.Image.pixelArea()
            )
            .divide(1e6)
            .reduceRegion(
                reducer=ee.Reducer.sum(),
                geometry=region,
                scale=30,
                maxPixels=1e9,
                bestEffort=True,
                tileScale=4
            )
            .get(band)
        )

        return ee.Number(
            ee.Algorithms.If(
                result,
                result,
                0
            )
        )

    stats = ee.Dictionary({
        "Permanent_km2": area(
            permanent,
            "Permanent_Water"
        ),
        "Seasonal_km2": area(
            seasonal,
            "Seasonal_Water"
        )
    }).getInfo()

    return (
        float(stats.get("Permanent_km2", 0)),
        float(stats.get("Seasonal_km2", 0))
    )


def create_permanent_seasonal_map(
    district_name,
    year
):
    """
    Separate visual classes:
      Blue  = permanent water
      Cyan  = seasonal water
    """
    region = get_water_region(
        district_name
    )

    persistence = get_monthly_water_persistence(
        region,
        year
    )

    classified = (
        ee.Image(0)
        .where(
            persistence.gt(0)
            .And(
                persistence.lt(10 / 12)
            ),
            1
        )
        .where(
            persistence.gte(10 / 12),
            2
        )
        .selfMask()
        .clip(region)
        .rename("Water_Type")
    )

    visualization = {
        "min": 1,
        "max": 2,
        "palette": [
            "22d3ee",  # seasonal
            "2563eb"   # permanent
        ]
    }

    map_data = classified.getMapId(
        visualization
    )

    center = (
        region
        .centroid()
        .coordinates()
        .getInfo()
    )

    m = folium.Map(
        location=[
            float(center[1]),
            float(center[0])
        ],
        zoom_start=10,
        control_scale=True,
        scrollWheelZoom=True
    )

    folium.TileLayer(
        tiles=map_data[
            "tile_fetcher"
        ].url_format,
        attr=(
            "Google Earth Engine • "
            "Dynamic World"
        ),
        name="Water Persistence",
        overlay=True,
        control=False
    ).add_to(m)

    legend = f"""
    <div style="
        position:fixed;
        z-index:9999;
        left:50%;
        bottom:18px;
        transform:translateX(-50%);
        background:rgba(2,12,8,.94);
        border:1px solid rgba(96,165,250,.4);
        border-radius:12px;
        padding:10px 15px;
        color:#e2eee7;
        font-family:Arial;
        font-size:12px;
    ">
        <b style="color:#2563eb;">🔵 Permanent</b>
        &nbsp; | &nbsp;
        <b style="color:#22d3ee;">🩵 Seasonal</b>
        <br>
        <span style="opacity:.8;">
            {year} • Monthly persistence
        </span>
    </div>
    """

    m.get_root().html.add_child(
        folium.Element(legend)
    )

    water_legend(m, 'persistence')
    add_map_orientation(m, district_name, region, f"Water persistence • {year}")
    return m


def create_water_side_by_side_map(
    district_name,
    from_year,
    to_year
):
    region = get_water_region(
        district_name
    )

    vis = {
        "min": 0,
        "max": 1,
        "palette": ["1d4ed8"]
    }

    before = get_water_mask_image(
        region,
        from_year
    ).getMapId(vis)

    after = get_water_mask_image(
        region,
        to_year
    ).getMapId(vis)

    center = (
        region
        .centroid()
        .coordinates()
        .getInfo()
    )

    m = folium.Map(
        location=[
            float(center[1]),
            float(center[0])
        ],
        zoom_start=10,
        control_scale=True,
        scrollWheelZoom=True
    )

    left = folium.TileLayer(
        tiles=before[
            "tile_fetcher"
        ].url_format,
        attr=(
            "Google Earth Engine • "
            "Dynamic World"
        ),
        name=f"{from_year} Water",
        overlay=True,
        control=False
    ).add_to(m)

    right = folium.TileLayer(
        tiles=after[
            "tile_fetcher"
        ].url_format,
        attr=(
            "Google Earth Engine • "
            "Dynamic World"
        ),
        name=f"{to_year} Water",
        overlay=True,
        control=False
    ).add_to(m)

    FixedSideBySideLayers(
        left,
        right
    ).add_to(m)

    legend = (
        "<div style='position:fixed;"
        "z-index:9999;left:50%;bottom:18px;"
        "transform:translateX(-50%);"
        "background:rgba(2,12,8,.94);"
        "border:1px solid rgba(96,165,250,.45);"
        "border-radius:12px;padding:9px 15px;"
        "color:#e2eee7;font-family:Arial;"
        "font-size:12px'>"
        f"<b style='color:#93c5fd'>"
        f"◀ {from_year} BEFORE</b>"
        "&nbsp;|&nbsp;"
        f"<b style='color:#60a5fa'>"
        f"{to_year} AFTER ▶</b>"
        "&nbsp;•&nbsp;WATER</div>"
    )

    m.get_root().html.add_child(
        folium.Element(legend)
    )

    water_legend(m, 'extent')
    add_map_orientation(m, district_name, region, f"Water comparison • {from_year} → {to_year}")
    return m


def water_risk_label(pct):
    if pct <= -20:
        return "HIGH"
    if pct <= -5:
        return "MODERATE"
    return "LOW"


# ============================================================
# RISK MODEL
# ============================================================

def calculate_risk(
    row,
    from_year,
    to_year
):

    ndvi = float(
        row[
            f"NDVI_{to_year}"
        ]
    )

    ndvi_change = float(
        row[
            f"NDVI_Change_{from_year}_{to_year}"
        ]
    )

    rainfall = float(
        row[
            f"Rainfall_{to_year}"
        ]
    )

    slope = float(
        row["Slope"]
    )


    score = 0


    # --------------------------------------------------------
    # NDVI
    # --------------------------------------------------------

    if ndvi < 0.35:

        score += 35

    elif ndvi < 0.55:

        score += 20

    else:

        score += 5


    # --------------------------------------------------------
    # NDVI CHANGE
    # --------------------------------------------------------

    if ndvi_change <= -0.15:

        score += 35

    elif ndvi_change < 0:

        score += 20

    else:

        score += 5


    # --------------------------------------------------------
    # RAINFALL
    # --------------------------------------------------------

    if rainfall < 500:

        score += 20

    elif rainfall < 1000:

        score += 10

    else:

        score += 3


    # --------------------------------------------------------
    # SLOPE
    # --------------------------------------------------------

    if slope >= 30:

        score += 10

    elif slope >= 15:

        score += 5


    probability = min(
        score / 100,
        0.99
    )


    if score >= 65:

        risk = "HIGH"

    elif score >= 40:

        risk = "MEDIUM"

    else:

        risk = "LOW"


    return risk, probability


# ============================================================
# ADD PREDICTIONS
# ============================================================

def add_predictions(
    data,
    from_year,
    to_year
):

    data = data.copy()


    predictions = data.apply(
        lambda row:
            calculate_risk(
                row,
                from_year,
                to_year
            ),
        axis=1
    )


    data["Risk_Level"] = (
        predictions.apply(
            lambda x: x[0]
        )
    )


    data["Risk_Probability"] = (
        predictions.apply(
            lambda x: x[1]
        )
    )


    return data


# ============================================================
# HOME PAGE
# ============================================================

def show_home():


    # --------------------------------------------------------
    # EKO HOME HERO — REFERENCE STYLE, NO CONTROLS IN ANIMATION
    # --------------------------------------------------------
    html("""
    <div class="eko-reference-hero">

        <div class="space-stars stars-a"></div>
        <div class="space-stars stars-b"></div>
        <div class="space-stars stars-c"></div>

        <div class="earth-horizon"></div>

        <div class="tn-hero-map">
            <div class="tn-hero-glow"></div>
            <div class="tn-hero-grid"></div>

            <span class="hero-node hn1"></span>
            <span class="hero-node hn2"></span>
            <span class="hero-node hn3"></span>
            <span class="hero-node hn4"></span>
            <span class="hero-node hn5"></span>
            <span class="hero-node hn6"></span>
            <span class="hero-node hn7"></span>
        </div>

        <div class="satellite-hero">
            <div class="sat-dish"></div>
            <div class="sat-body"></div>
            <div class="sat-wing sat-wing-left"></div>
            <div class="sat-wing sat-wing-right"></div>
            <div class="sat-light"></div>
            <div class="sat-scan"></div>
        </div>

        <div class="hero-orbit orbit-one"></div>
        <div class="hero-orbit orbit-two"></div>

        <div class="hero-radar radar-a"></div>
        <div class="hero-radar radar-b"></div>
        <div class="hero-radar radar-c"></div>

        <div class="eko-reference-brand">
            <div class="eko-reference-logo">EKO</div>
            <div class="eko-reference-dot"></div>

            <div class="eko-reference-name">
                ENVIRONMENTAL KNOWLEDGE &amp; OBSERVATION
            </div>

            <div class="eko-reference-description">
                AI-Powered Forest Intelligence for Monitoring Vegetation Health,
                Environmental Conditions &amp; Forest Degradation across Tamil Nadu
            </div>
        </div>

        <div class="eko-reference-status">
            <span class="status-pulse"></span>
            SATELLITE INTELLIGENCE
            <span class="status-divider">|</span>
            SENTINEL-2
            <span class="status-divider">|</span>
            GOOGLE EARTH ENGINE
        </div>

    </div>
    """)



    # Home is intentionally ONLY the EKO landing page and module choices.
    # District/year controls are kept on the next page.

    html("""
    <div class="eko-resource-heading">
        <div class="eko-resource-kicker">NATURAL RESOURCE INTELLIGENCE</div>
        <div class="eko-resource-title">Choose a monitoring module</div>
        <div class="eko-resource-subtitle">
            Select a resource to begin your analysis.
        </div>
    </div>
    """)

    hc1, hc2, hc3 = st.columns(3)

    with hc1:
        if st.button(
            "🌲  FOREST MANAGEMENT",
            use_container_width=True,
            type="primary",
            key="home_forest"
        ):
            st.session_state.module = "forest"
            st.session_state.page = "forest_select"
            st.rerun()

        html("""
        <div class="resource-card-caption">
            Forest health • vegetation change • risk analysis
        </div>
        """)

    with hc2:
        if st.button(
            "💧  WATER MANAGEMENT",
            use_container_width=True,
            type="primary",
            key="home_water"
        ):
            st.session_state.module = "water"
            st.session_state.page = "water_select"
            st.rerun()

        html("""
        <div class="resource-card-caption">
            Water extent • water change • rainfall context
        </div>
        """)

    with hc3:
        if st.button(
            "🌾  LAND MANAGEMENT",
            use_container_width=True,
            type="primary",
            key="home_land"
        ):
            st.session_state.module = "land"
            st.session_state.page = "land_select"
            st.rerun()

        html("""
        <div class="resource-card-caption">
            Land cover • land conversion • sustainable options
        </div>
        """)


# ============================================================
# RESOURCE SELECTION PAGES
# ============================================================

def show_resource_selection(resource):

    is_forest = resource == "forest"

    if resource == "forest":
        title = "Forest Management"
        icon = "🌲"
        description = "Select a district and comparison period for forest analysis."
        button_label = "🛰️  START FOREST ANALYSIS"
    elif resource == "water":
        title = "Water Management"
        icon = "💧"
        description = "Select a district and comparison period for water analysis."
        button_label = "💧  START WATER ANALYSIS"
    else:
        title = "Land Management"
        icon = "🌾"
        description = "Select a district and comparison period for land-cover analysis."
        button_label = "🌾  START LAND ANALYSIS"

    html(
        f"""
        <div class="selection-page-top">
            <div class="selection-page-brand">EKO</div>
            <div class="selection-page-resource">
                {icon} {title}
            </div>
            <div class="selection-page-description">
                {description}
            </div>
        </div>
        """
    )

    if st.button(
        "← BACK TO EKO HOME",
        key=f"{resource}_selection_back"
    ):
        st.session_state.page = "home"
        st.rerun()

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    selection_image = (
        "https://images.unsplash.com/photo-1448375240586-882707db888b?q=80&w=1600&auto=format&fit=crop"
        if is_forest
        else
        (
            "https://images.unsplash.com/photo-1500534623283-312aade485b7"
            "?q=80&w=1600&auto=format&fit=crop"
            if resource == "land"
            else
            "https://api.www.labxchange.org/api/v1/xblocks/lb%3ALabXchange%3A3252a760%3Ahtml%3A1/storage/ocean-11738846921159-fa34907cf20e27677e44fb480c9e112a.jpg"
        )
    )

    html(
        f"""
        <div class="resource-selection-image"
             style="background-image:
             linear-gradient(
                 rgba(1,15,10,.28),
                 rgba(1,15,10,.86)
             ),
             url('{selection_image}');">
            <div class="resource-selection-image-label">
                <span>{icon}</span>
                <b>{title.upper()}</b>
            </div>
        </div>
        """
    )

    html(
        f"""
        <div class="selection-header">
            <div class="selection-kicker">
                {icon} {title.upper()}
            </div>
            <div class="selection-title">
                Choose your district & comparison years
            </div>
            <div class="selection-subtitle">
                {description}
            </div>
        </div>
        """
    )

    if not ee_ready:
        st.warning("Earth Engine is not connected yet. Add the EKO Earth Engine service-account secret in Streamlit Cloud settings, then refresh the app.")

    c1, c2, c3 = st.columns(3)

    with c1:
        selected_district = st.selectbox(
            "📍 SELECT DISTRICT",
            DISTRICTS,
            index=(
                DISTRICTS.index(st.session_state.district)
                if st.session_state.district in DISTRICTS
                else 0
            ),
            key=f"{resource}_district_select"
        )

    with c2:
        selected_from_year = st.selectbox(
            "📅 FROM YEAR",
            YEARS,
            index=(
                YEARS.index(st.session_state.from_year)
                if st.session_state.from_year in YEARS
                else max(0, len(YEARS) - 2)
            ),
            key=f"{resource}_from_year_select"
        )

    with c3:
        valid_to_years = [
            y for y in YEARS
            if y > selected_from_year
        ]

        if not valid_to_years:
            st.error("Choose an earlier From Year.")
            selected_to_year = selected_from_year
        else:
            selected_to_year = st.selectbox(
                "📅 TO YEAR",
                valid_to_years,
                index=(
                    valid_to_years.index(st.session_state.year)
                    if st.session_state.year in valid_to_years
                    else len(valid_to_years) - 1
                ),
                key=f"{resource}_to_year_select"
            )

    html("""
    <div class="selection-flow-note">
        <span>1</span> Select district
        <span>→</span>
        <span>2</span> Select years
        <span>→</span>
        <span>3</span> Open prediction dashboard
    </div>
    """)

    if st.button(
        button_label,
        use_container_width=True,
        type="primary",
        key=f"{resource}_start_analysis"
    ):

        if not ee_ready:
            st.error(
                "Earth Engine is not initialized. Authenticate it first."
            )

        elif selected_from_year >= selected_to_year:
            st.error("From Year must be earlier than To Year.")

        else:
            st.session_state.district = selected_district
            st.session_state.from_year = selected_from_year
            st.session_state.year = selected_to_year
            st.session_state.data = None
            st.session_state.selected_index = None

            # Forest keeps the existing prediction dashboard.
            # Water opens the new Water prediction dashboard.
            st.session_state.page = (
                "dashboard"
                if resource == "forest"
                else (
                    "water"
                    if resource == "water"
                    else "land"
                )
            )

            st.rerun()

    html(
        f"""
        <div class="selection-page-footer">
            EKO • {title} • Earth Engine Intelligence
        </div>
        """
    )


# ============================================================
# DASHBOARD
# ============================================================

def show_dashboard():

    district = st.session_state.district
    from_year = st.session_state.from_year
    year = st.session_state.year


    # ========================================================
    # HEADER
    # ========================================================

    html(
        f"""
        <div class="dashboard-header">

            <div style="
                display:flex;
                justify-content:space-between;
                align-items:center;
            ">

                <div>

                    <div class="dashboard-logo">
                        EKO
                    </div>

                    <div class="dashboard-subtitle">
                        Environmental Knowledge & Observation
                    </div>

                </div>

                <div class="online">
                    <span class="online-dot"></span>
                    EARTH ENGINE CONNECTED
                </div>

            </div>

            <div style="
                margin-top:15px;
                color:#a7f3d0;
                font-size:14px;
            ">

                📍 <b>{district}</b>
                &nbsp;&nbsp; | &nbsp;&nbsp;
                📅 <b>{from_year} → {year}</b>

            </div>

        </div>
        """,
        unsafe_allow_html=True
    )


    if st.button(
        "← Back to Home"
    ):

        st.session_state.page = (
            "home"
        )

        st.session_state.data = None

        st.session_state.selected_index = (
            None
        )

        st.rerun()


    # ========================================================
    # GET EARTH ENGINE DATA
    # ========================================================

    if st.session_state.data is None:

        with st.spinner(
            "🛰️ EKO is collecting forest data from Earth Engine..."
        ):

            try:

                raw_data = (
                    get_earth_engine_data(
                        district,
                        from_year,
                        year
                    )
                )

            except Exception as e:

                st.error(
                    "Earth Engine data collection failed."
                )

                st.exception(e)

                return


        if raw_data.empty:

            st.error(
                "No forest pixels were returned "
                "for this district and year."
            )

            return


        with st.spinner(
            "🤖 Generating forest risk predictions..."
        ):

            final_data = add_predictions(
                raw_data,
                from_year,
                year
            )


        st.session_state.data = (
            final_data
        )


    df = (
        st.session_state.data
        .copy()
    )


    # ========================================================
    # DYNAMIC COLUMNS
    # ========================================================

    ndvi_col = (
        f"NDVI_{year}"
    )

    previous_ndvi_col = (
        f"NDVI_{from_year}"
    )

    change_col = (
        f"NDVI_Change_{from_year}_{year}"
    )

    rainfall_col = (
        f"Rainfall_{year}"
    )


    # ========================================================
    # COUNTS
    # ========================================================

    high = int(
        (
            df["Risk_Level"]
            == "HIGH"
        ).sum()
    )

    medium = int(
        (
            df["Risk_Level"]
            == "MEDIUM"
        ).sum()
    )

    low = int(
        (
            df["Risk_Level"]
            == "LOW"
        ).sum()
    )


    # ========================================================
    # FOREST INTELLIGENCE
    # ========================================================

    html(
        '<div class="panel-title">🌲 Forest Intelligence</div>',
        unsafe_allow_html=True
    )


    k1, k2, k3, k4 = st.columns(4)


    with k1:

        html(
            f"""
            <div class="kpi">

                <div class="kpi-label">
                    🌲 FOREST DATA POINTS
                </div>

                <div class="kpi-value">
                    {len(df):,}
                </div>

            </div>
            """,
            unsafe_allow_html=True
        )


    with k2:

        html(
            f"""
            <div class="kpi"
                 style="
                 border-color:
                 rgba(239,68,68,.35);
                 ">

                <div class="kpi-label">
                    🔴 HIGH RISK
                </div>

                <div class="kpi-value">
                    {high:,}
                </div>

            </div>
            """,
            unsafe_allow_html=True
        )


    with k3:

        html(
            f"""
            <div class="kpi"
                 style="
                 border-color:
                 rgba(245,158,11,.35);
                 ">

                <div class="kpi-label">
                    🟡 MEDIUM RISK
                </div>

                <div class="kpi-value">
                    {medium:,}
                </div>

            </div>
            """,
            unsafe_allow_html=True
        )


    with k4:

        html(
            f"""
            <div class="kpi"
                 style="
                 border-color:
                 rgba(34,197,94,.35);
                 ">

                <div class="kpi-label">
                    🟢 LOW RISK
                </div>

                <div class="kpi-value">
                    {low:,}
                </div>

            </div>
            """,
            unsafe_allow_html=True
        )


    # ========================================================
    # YEAR COMPARISON SUMMARY
    # ========================================================

    html(
        f"""
        <div class="comparison-summary">
            <div class="comparison-summary-kicker">
                📊 FOREST CHANGE COMPARISON
            </div>
            <div class="comparison-years">
                <span>{from_year}</span>
                <b>→</b>
                <span>{year}</span>
            </div>
            <div class="comparison-summary-text">
                Sentinel-2 observations are compared across the selected
                period. Risk scoring uses the To Year conditions and the
                NDVI change between the selected years.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


    # ========================================================
    # ENVIRONMENTAL VALUES
    # ========================================================

    avg_ndvi = float(
        df[ndvi_col].mean()
    )

    avg_change = float(
        df[change_col].mean()
    )

    avg_rainfall = float(
        df[rainfall_col].mean()
    )

    avg_elevation = float(
        df["Elevation"].mean()
    )

    avg_slope = float(
        df["Slope"].mean()
    )


    html(
        '<div class="panel-title" style="margin-top:25px;">🌿 Environmental Indicators</div>',
        unsafe_allow_html=True
    )


    e1, e2, e3, e4, e5 = st.columns(5)


    with e1:

        st.metric(
            "🌿 Average NDVI",
            f"{avg_ndvi:.3f}"
        )


    with e2:

        st.metric(
            "📉 NDVI Change",
            f"{avg_change:+.3f}"
        )


    with e3:

        st.metric(
            "🌧️ Rainfall",
            f"{avg_rainfall:.1f} mm"
        )


    with e4:

        st.metric(
            "⛰️ Elevation",
            f"{avg_elevation:.0f} m"
        )


    with e5:

        st.metric(
            "📐 Slope",
            f"{avg_slope:.1f}°"
        )


    # ========================================================
    # BEFORE / AFTER NDVI MAP SLIDER
    # ========================================================

    html(
        f"""
        <div class="panel-title" style="margin-top:28px;">
            🔄 Before / After Forest Comparison
        </div>
        <div class="comparison-slider-intro">
            <b>Drag the vertical divider</b> across the map to reveal
            <b>{from_year}</b> on the left and <b>{year}</b> on the right.
            These are real forest-masked Sentinel-2 NDVI raster layers,
            using the same Earth Engine sources as the rest of EKO.
        </div>
        """,
        unsafe_allow_html=True
    )

    try:

        comparison_map = create_real_ndvi_side_by_side_map(
            district,
            from_year,
            year
        )

        # folium_static is deliberately used here because SideBySideLayers
        # can fail to initialize inside st_folium in some environments.
        folium_static(
            comparison_map,
            width=None,
            height=590
        )
        render_eko_legend(
            "🎨 FOREST MAP — WHAT THE COLORS MEAN",
            FOREST_LEGEND_ITEMS,
            "rgba(52,211,153,.45)"
        )

        render_location_info(
            district,
            from_year,
            year,
            "Forest map • selected district"
        )

        render_eko_legend(
            "🎨 FOREST MAP COLORS",
            FOREST_LEGEND_ITEMS,
            "rgba(52,211,153,.40)"
        )


    except Exception as slider_error:

        st.error(
            "The Before/After map could not be loaded."
        )

        st.caption(
            f"Earth Engine/Leaflet detail: {slider_error}"
        )

    html(
        f"""
        <div class="comparison-slider-labels">
            <span class="before-label">◀ {from_year} — BEFORE</span>
            <span class="after-label">{year} — AFTER ▶</span>
        </div>

        <div class="ndvi-slider-legend">
            <span><i style="background:#8b0000"></i>Very Low</span>
            <span><i style="background:#ef4444"></i>Low</span>
            <span><i style="background:#f59e0b"></i>Moderate</span>
            <span><i style="background:#eab308"></i>Healthy</span>
            <span><i style="background:#15803d"></i>High</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ========================================================
    # EXISTING RISK MAP — UNCHANGED
    # ========================================================

    # ========================================================

    html(
        '<div class="panel-title" style="margin-top:25px;">🗺️ Interactive Forest Risk Map</div>',
        unsafe_allow_html=True
    )


    # --------------------------------------------------------
    # MAP CENTER
    # --------------------------------------------------------

    if (
        st.session_state.selected_index
        is not None
        and
        st.session_state.selected_index
        in df.index
    ):

        selected_map_row = df.loc[
            st.session_state.selected_index
        ]

        map_center = [

            float(
                selected_map_row[
                    "Latitude"
                ]
            ),

            float(
                selected_map_row[
                    "Longitude"
                ]
            )

        ]

        map_zoom = 16

    else:

        map_center = [

            float(
                df["Latitude"].mean()
            ),

            float(
                df["Longitude"].mean()
            )

        ]

        map_zoom = 10


    m = folium.Map(

        location=map_center,

        zoom_start=map_zoom,

        control_scale=True,

        scrollWheelZoom=True

    )


    # ========================================================
    # SATELLITE TILE
    # ========================================================

    folium.TileLayer(

        tiles=(
            "https://server.arcgisonline.com/"
            "ArcGIS/rest/services/"
            "World_Imagery/MapServer/tile/"
            "{z}/{y}/{x}"
        ),

        attr="Esri World Imagery",

        name="Satellite",

        overlay=False,

        control=True

    ).add_to(m)


    # ========================================================
    # STREET TILE
    # ========================================================

    folium.TileLayer(

        "OpenStreetMap",

        name="Street",

        overlay=False,

        control=True

    ).add_to(m)


    # ========================================================
    # RISK MARKERS
    # ========================================================

    for index, row in df.iterrows():

        if (
            pd.isna(
                row["Latitude"]
            )
            or
            pd.isna(
                row["Longitude"]
            )
        ):

            continue


        risk = str(
            row["Risk_Level"]
        ).upper()


        if risk == "HIGH":

            marker_color = "red"

        elif risk == "MEDIUM":

            marker_color = "orange"

        else:

            marker_color = "green"


        folium.CircleMarker(

            location=[

                float(
                    row["Latitude"]
                ),

                float(
                    row["Longitude"]
                )

            ],

            radius=5,

            color=marker_color,

            fill=True,

            fill_color=marker_color,

            fill_opacity=.82,

            weight=1,

            tooltip=(
                f"{risk} | "
                f"{row['Risk_Probability']:.1%}"
            ),

            popup=folium.Popup(

                f"""
                <b>🌲 EKO Forest Prediction</b>
                <hr>

                <b>Risk:</b>
                {risk}

                <br>

                <b>Probability:</b>
                {row['Risk_Probability']:.1%}

                <br>

                <b>NDVI:</b>
                {row[ndvi_col]:.3f}

                <br>

                <b>NDVI Change:</b>
                {row[change_col]:+.3f}

                <br>

                <b>Rainfall:</b>
                {row[rainfall_col]:.1f} mm

                <br>

                <b>Elevation:</b>
                {row['Elevation']:.0f} m

                <br>

                <b>Slope:</b>
                {row['Slope']:.1f}°

                """,

                max_width=280

            )

        ).add_to(m)


    # ========================================================
    # SELECTED MARKER
    # ========================================================

    if (
        st.session_state.selected_index
        is not None
        and
        st.session_state.selected_index
        in df.index
    ):

        selected = df.loc[
            st.session_state.selected_index
        ]


        folium.CircleMarker(

            location=[

                float(
                    selected[
                        "Latitude"
                    ]
                ),

                float(
                    selected[
                        "Longitude"
                    ]
                )

            ],

            radius=17,

            color="#38bdf8",

            weight=5,

            fill=True,

            fill_color="white",

            fill_opacity=1,

            tooltip="📍 SELECTED LOCATION"

        ).add_to(m)


        folium.CircleMarker(

            location=[

                float(
                    selected[
                        "Latitude"
                    ]
                ),

                float(
                    selected[
                        "Longitude"
                    ]
                )

            ],

            radius=5,

            color="white",

            fill=True,

            fill_color="white",

            fill_opacity=1

        ).add_to(m)


    folium.LayerControl().add_to(m)


    st_folium(

        m,

        width=None,

        height=560,

        key=(
            f"map_{district}_{from_year}_{year}_"
            f"{st.session_state.selected_index}"
        )

    )


    # ========================================================
    # PREDICTION TABLE
    # ========================================================

    html(
        '<div class="panel-title" style="margin-top:25px;">📋 Prediction Data</div>',
        unsafe_allow_html=True
    )


    table_columns = [

        "Latitude",

        "Longitude",

        "Risk_Level",

        "Risk_Probability",

        ndvi_col,

        change_col,

        rainfall_col,

        "Elevation",

        "Slope"

    ]


    display_df = df[
        table_columns
    ].copy()


    display_df["Risk_Probability"] = (
        display_df[
            "Risk_Probability"
        ]
        .apply(
            lambda x:
                f"{x:.1%}"
        )
    )


    event = st.dataframe(

        display_df,

        use_container_width=True,

        height=520,

        hide_index=True,

        on_select="rerun",

        selection_mode="single-row",

        key=(
            f"prediction_table_"
            f"{district}_{from_year}_{year}"
        )

    )


    # ========================================================
    # TABLE → MAP
    # ========================================================

    if (
        event is not None
        and
        len(
            event.selection.rows
        ) > 0
    ):

        selected_position = (
            event.selection.rows[0]
        )


        selected_original_index = (
            df.index[
                selected_position
            ]
        )


        if (
            st.session_state.selected_index
            != selected_original_index
        ):

            st.session_state.selected_index = (
                selected_original_index
            )

            st.rerun()


    # ========================================================
    # SELECTED PREDICTION
    # ========================================================

    if (
        st.session_state.selected_index
        is not None
        and
        st.session_state.selected_index
        in df.index
    ):

        selected = df.loc[
            st.session_state.selected_index
        ]


        risk = str(
            selected[
                "Risk_Level"
            ]
        ).upper()


        probability = float(
            selected[
                "Risk_Probability"
            ]
        )


        ndvi = float(
            selected[
                ndvi_col
            ]
        )


        ndvi_change = float(
            selected[
                change_col
            ]
        )


        rainfall = float(
            selected[
                rainfall_col
            ]
        )


        elevation = float(
            selected[
                "Elevation"
            ]
        )


        slope = float(
            selected[
                "Slope"
            ]
        )


        # ====================================================
        # WHY THIS RISK
        # ====================================================

        reasons = []


        if ndvi < 0.35:

            reasons.append(
                "low current vegetation health"
            )

        elif ndvi < 0.55:

            reasons.append(
                "moderate vegetation health"
            )


        if ndvi_change <= -0.15:

            reasons.append(
                "strong vegetation decline"
            )

        elif ndvi_change < 0:

            reasons.append(
                "declining vegetation health"
            )


        if rainfall < 500:

            reasons.append(
                "low rainfall"
            )


        if slope >= 30:

            reasons.append(
                "steep terrain"
            )


        if not reasons:

            reasons.append(
                "no strong degradation signal"
            )


        reason_text = ", ".join(
            reasons
        )


        if risk == "HIGH":

            risk_color = "#ef4444"

        elif risk == "MEDIUM":

            risk_color = "#f59e0b"

        else:

            risk_color = "#22c55e"


        html(
            f"""
            <div class="ai-panel">

                <div class="panel-title">
                    🤖 Why This Risk?
                </div>

                <div style="
                    color:#86efac;
                    font-size:11px;
                    font-weight:700;
                ">
                    EKO ENVIRONMENTAL INTERPRETATION
                </div>

                <div style="
                    color:{risk_color};
                    font-size:31px;
                    font-weight:900;
                    margin-top:7px;
                ">
                    {risk} RISK
                </div>

                <div style="
                    color:#d1fae5;
                    font-size:13px;
                    margin-top:4px;
                ">
                    Prediction probability:
                    <b>{probability:.1%}</b>
                </div>

                <br>

                <div class="factor-grid">

                    <div class="factor-card">
                        <div class="factor-name">
                            🌿 NDVI
                        </div>

                        <div class="factor-value">
                            {ndvi:.3f}
                        </div>
                    </div>

                    <div class="factor-card">
                        <div class="factor-name">
                            📉 NDVI CHANGE
                        </div>

                        <div class="factor-value">
                            {ndvi_change:+.3f}
                        </div>
                    </div>

                    <div class="factor-card">
                        <div class="factor-name">
                            🌧️ RAINFALL
                        </div>

                        <div class="factor-value">
                            {rainfall:.1f} mm
                        </div>
                    </div>

                    <div class="factor-card">
                        <div class="factor-name">
                            ⛰️ ELEVATION
                        </div>

                        <div class="factor-value">
                            {elevation:.0f} m
                        </div>
                    </div>

                </div>

                <br>

                <div class="factor-grid">

                    <div class="factor-card">
                        <div class="factor-name">
                            📐 SLOPE
                        </div>

                        <div class="factor-value">
                            {slope:.1f}°
                        </div>
                    </div>

                    <div class="factor-card">
                        <div class="factor-name">
                            📍 LATITUDE
                        </div>

                        <div class="factor-value">
                            {selected['Latitude']:.5f}
                        </div>
                    </div>

                    <div class="factor-card">
                        <div class="factor-name">
                            📍 LONGITUDE
                        </div>

                        <div class="factor-value">
                            {selected['Longitude']:.5f}
                        </div>
                    </div>

                    <div class="factor-card">
                        <div class="factor-name">
                            📅 YEAR
                        </div>

                        <div class="factor-value">
                            {year}
                        </div>
                    </div>

                </div>

                <hr style="
                    border:0;
                    border-top:
                    1px solid
                    rgba(255,255,255,.08);
                    margin:22px 0;
                ">

                <div style="
                    color:#ecfdf5;
                    font-size:16px;
                    font-weight:800;
                ">
                    💡 Why?
                </div>

                <div style="
                    color:#a7f3d0;
                    line-height:1.7;
                    font-size:14px;
                    margin-top:8px;
                ">

                    This location is classified as
                    <b>{risk} RISK</b>.

                    The current indicators show
                    {reason_text}.

                    These environmental conditions
                    contribute to the current EKO
                    risk assessment.

                </div>

            </div>
            """,
            unsafe_allow_html=True
        )


    # ========================================================
    # DOWNLOAD GENERATED CSV
    # ========================================================

    html(
        '<div class="panel-title" style="margin-top:25px;">📥 Prediction Dataset</div>',
        unsafe_allow_html=True
    )


    csv_data = df.to_csv(
        index=False
    )


    filename = (
        f"EKO_{district}_{from_year}_{year}"
        .replace(" ", "_")
        + ".csv"
    )


    st.download_button(

        label="⬇️ Download Generated CSV",

        data=csv_data,

        file_name=filename,

        mime="text/csv",

        use_container_width=False

    )


    # ========================================================
    # CHART AREA
    # ========================================================

    html(
        f'<div class="panel-title" style="margin-top:30px;">📊 Environmental Analytics</div>'
        f'<div class="comparison-slider-intro">Annual trend: <b>{from_year} → {year}</b> — every available year in the selected interval is included.</div>',
        unsafe_allow_html=True
    )


    chart_option = st.selectbox(

        "Choose an analysis",

        [

            "📈 Vegetation Health Trend",

            "📊 Risk Distribution",

            "🌿 Environmental Indicators"

        ],

        key="eko_chart_choice"

    )


    # ========================================================
    # VEGETATION TREND
    # ========================================================

    if chart_option == (
        "📈 Vegetation Health Trend"
    ):

        if (
            st.session_state.selected_index
            is None
        ):

            st.info(
                "📍 Select a prediction row "
                "to view the vegetation trend."
            )

        else:

            selected = df.loc[
                st.session_state.selected_index
            ]


            current_ndvi = float(
                selected[
                    ndvi_col
                ]
            )

            change = float(
                selected[
                    change_col
                ]
            )

            with st.spinner(
                f"Loading annual NDVI trend from "
                f"{from_year} to {year}..."
            ):

                yearly_trend = get_yearly_ndvi_trend(
                    district,
                    from_year,
                    year
                )

            if yearly_trend.empty:

                st.warning(
                    "Annual NDVI values could not be calculated."
                )

            else:

                trend_data = (
                    yearly_trend
                    .set_index("Year")
                )

                st.line_chart(
                    trend_data,
                    y="NDVI",
                    use_container_width=True,
                    height=350
                )

                # Show every year explicitly below the chart.
                year_columns = st.columns(
                    len(yearly_trend)
                    if len(yearly_trend) <= 8
                    else 8
                )

                for i, row in yearly_trend.iterrows():

                    col = year_columns[
                        i % len(year_columns)
                    ]

                    with col:
                        st.metric(
                            str(int(row["Year"])),
                            f'{row["NDVI"]:.3f}'
                        )


            if change < 0:

                st.warning(
                    f"📉 NDVI decreased by "
                    f"{abs(change):.3f}"
                )

            elif change > 0:

                st.success(
                    f"📈 NDVI increased by "
                    f"{change:.3f}"
                )

            else:

                st.info(
                    "➡️ NDVI remained stable."
                )


    # ========================================================
    # RISK DISTRIBUTION
    # ========================================================

    elif chart_option == (
        "📊 Risk Distribution"
    ):

        risk_chart = pd.DataFrame({

            "Risk Level": [

                "LOW",

                "MEDIUM",

                "HIGH"

            ],

            "Locations": [

                low,

                medium,

                high

            ]

        })


        st.bar_chart(

            risk_chart.set_index(
                "Risk Level"
            ),

            y="Locations",

            use_container_width=True,

            height=350

        )


    # ========================================================
    # ENVIRONMENTAL INDICATORS
    # ========================================================

    elif chart_option == (
        "🌿 Environmental Indicators"
    ):

        environment_data = pd.DataFrame({

            "Indicator": [

                "NDVI",

                "NDVI Change",

                "Rainfall",

                "Elevation",

                "Slope"

            ],

            "Value": [

                avg_ndvi,

                avg_change,

                avg_rainfall,

                avg_elevation,

                avg_slope

            ]

        })


        st.bar_chart(

            environment_data.set_index(
                "Indicator"
            ),

            y="Value",

            use_container_width=True,

            height=350

        )


    # ========================================================
    # FOOTER
    # ========================================================

    html(
        """
        <div style="
            text-align:center;
            color:#6b7280;
            font-size:11px;
            padding:30px;
        ">

            🌿 <b>EKO</b>
            <br><br>

            Environmental Knowledge & Observation

            <br><br>

            Sentinel-2 • Earth Engine •
            Environmental Intelligence

        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# WATER DASHBOARD
# ============================================================

def show_water_dashboard():

    district = st.session_state.district
    from_year = st.session_state.from_year
    to_year = st.session_state.year

    html(
        f"""
        <div class="dashboard-header water-dashboard-header">
            <div class="dashboard-kicker">
                EKO WATER INTELLIGENCE
            </div>
            <div class="dashboard-title">
                💧 Surface Water Monitoring
            </div>
            <div class="dashboard-subtitle">
                📍 <b>{district}</b>
                &nbsp;|&nbsp;
                📅 <b>{from_year} → {to_year}</b>
            </div>
        </div>
        """
    )

    if st.button(
        "← BACK TO EKO HOME",
        key="water_back"
    ):
        st.session_state.page = "home"
        st.session_state.module = "water"
        st.rerun()

    # --------------------------------------------------------
    # ONE ANNUAL WATER REQUEST
    # --------------------------------------------------------

    with st.spinner(
        "Loading annual water history..."
    ):
        (
            yearly,
            start_area,
            end_area,
            pct
        ) = get_water_summary(
            district,
            from_year,
            to_year
        )

    delta = end_area - start_area
    risk = water_risk_label(pct)

    # --------------------------------------------------------
    # ONE ANNUAL RAINFALL REQUEST
    # --------------------------------------------------------

    with st.spinner(
        "Loading rainfall history..."
    ):
        rain = get_water_rainfall_yearly(
            district,
            from_year,
            to_year
        )

    # --------------------------------------------------------
    # PERMANENT / SEASONAL
    # --------------------------------------------------------

    with st.spinner(
        f"Calculating permanent and seasonal water for {to_year}..."
    ):
        (
            permanent_area,
            seasonal_area
        ) = get_permanent_seasonal_stats(
            district,
            to_year
        )

    # --------------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------------

    k1, k2, k3, k4 = st.columns(4)

    with k1:
        st.metric(
            f"Water Area {from_year}",
            f"{start_area:.2f} km²"
        )

    with k2:
        st.metric(
            f"Water Area {to_year}",
            f"{end_area:.2f} km²"
        )

    with k3:
        st.metric(
            "Water Change",
            f"{pct:+.2f}%",
            f"{delta:+.2f} km²"
        )

    with k4:
        st.metric(
            "Water Status",
            risk
        )

    # --------------------------------------------------------
    # PERMANENT / SEASONAL CARDS
    # --------------------------------------------------------

    html(
        f"""
        <div class="panel-title" style="margin-top:30px;">
            💧 Water Persistence — {to_year}
        </div>
        <div class="comparison-slider-intro">
            Permanent and seasonal water are separated using
            monthly water persistence.
        </div>
        """
    )

    p1, p2, p3 = st.columns(3)

    with p1:
        st.metric(
            "🔵 Permanent Water",
            f"{permanent_area:.2f} km²"
        )

    with p2:
        st.metric(
            "🩵 Seasonal Water",
            f"{seasonal_area:.2f} km²"
        )

    with p3:
        total_persistent = (
            permanent_area + seasonal_area
        )

        st.metric(
            "Total Detected",
            f"{total_persistent:.2f} km²"
        )

    # --------------------------------------------------------
    # BEFORE / AFTER
    # --------------------------------------------------------

    html(
        f"""
        <div class="panel-title" style="margin-top:30px;">
            🔄 Before / After Water Comparison
        </div>
        <div class="comparison-slider-intro">
            <b>Drag the vertical divider</b>
            to compare surface water in
            <b>{from_year}</b> and <b>{to_year}</b>.
        </div>
        """
    )

    try:

        folium_static(
            create_water_side_by_side_map(
                district,
                from_year,
                to_year
            ),
            width=None,
            height=560
        )

        render_eko_legend(
            "🎨 BEFORE / AFTER WATER — WHAT THE COLORS MEAN",
            WATER_EXTENT_LEGEND_ITEMS,
            "rgba(96,165,250,.45)"
        )

        render_location_info(
            district,
            from_year,
            to_year,
            "Water comparison"
        )


    except Exception as e:

        st.error(
            "The water comparison map could not be loaded."
        )

        st.caption(
            f"Earth Engine/Leaflet detail: {e}"
        )

    # --------------------------------------------------------
    # WATER GAIN / LOSS MAP
    # --------------------------------------------------------

    html(
        f"""
        <div class="panel-title" style="margin-top:30px;">
            🗺️ Water Gain / Loss Map
        </div>
        <div class="comparison-slider-intro">
            🔴 Lost &nbsp; • &nbsp;
            ⚪ Stable &nbsp; • &nbsp;
            🔵 Gained
            &nbsp; between {from_year} and {to_year}.
        </div>
        """
    )

    try:

        folium_static(
            create_water_change_map(
                district,
                from_year,
                to_year
            ),
            width=None,
            height=500
        )

        render_eko_legend(
            "🎨 WATER GAIN / LOSS — WHAT THE COLORS MEAN",
            WATER_CHANGE_LEGEND_ITEMS,
            "rgba(96,165,250,.45)"
        )

        render_location_info(
            district,
            from_year,
            to_year,
            "Water gain / loss"
        )


    except Exception as e:

        st.error(
            "The water change map could not be loaded."
        )

        st.caption(
            f"Earth Engine detail: {e}"
        )

    # --------------------------------------------------------
    # PERMANENT / SEASONAL MAP
    # --------------------------------------------------------

    html(
        f"""
        <div class="panel-title" style="margin-top:30px;">
            🗺️ Permanent vs Seasonal Water
        </div>
        <div class="comparison-slider-intro">
            🔵 Permanent = water detected in 10–12 months.
            🩵 Seasonal = water detected in 1–9 months.
        </div>
        """
    )

    try:

        folium_static(
            create_permanent_seasonal_map(
                district,
                to_year
            ),
            width=None,
            height=500
        )

        render_eko_legend(
            "🎨 PERMANENT vs SEASONAL — WHAT THE COLORS MEAN",
            WATER_PERSISTENCE_LEGEND_ITEMS,
            "rgba(96,165,250,.45)"
        )

        render_location_info(
            district,
            from_year,
            to_year,
            "Permanent vs seasonal water"
        )


    except Exception as e:

        st.error(
            "The permanent/seasonal map could not be loaded."
        )

        st.caption(
            f"Earth Engine detail: {e}"
        )

    # --------------------------------------------------------
    # ANNUAL WATER TREND
    # --------------------------------------------------------

    html(
        f"""
        <div class="panel-title" style="margin-top:30px;">
            📈 Annual Water Extent Trend
        </div>
        <div class="comparison-slider-intro">
            Every year from <b>{from_year}</b> to
            <b>{to_year}</b> is included.
        </div>
        """
    )

    if not yearly.empty:

        st.line_chart(
            yearly.set_index("Year"),
            y="Water_Area_km2",
            use_container_width=True,
            height=350
        )

    # --------------------------------------------------------
    # RAINFALL TREND
    # --------------------------------------------------------

    html(
        """
        <div class="panel-title" style="margin-top:30px;">
            🌧️ Rainfall Context
        </div>
        <div class="comparison-slider-intro">
            Annual CHIRPS rainfall is shown as environmental context.
        </div>
        """
    )

    if not rain.empty:

        st.line_chart(
            rain.set_index("Year"),
            y="Rainfall_mm",
            use_container_width=True,
            height=300
        )

    # --------------------------------------------------------
    # STATUS
    # --------------------------------------------------------

    html(
        '<div class="panel-title" style="margin-top:30px;">'
        '⚠️ Water Change Assessment'
        '</div>'
    )

    if pct <= -20:

        st.error(
            f"Significant surface-water decrease detected: "
            f"{pct:.2f}%."
        )

    elif pct <= -5:

        st.warning(
            f"Moderate surface-water decrease detected: "
            f"{pct:.2f}%."
        )

    elif pct >= 5:

        st.success(
            f"Surface-water extent increased by "
            f"{pct:.2f}%."
        )

    else:

        st.info(
            f"Surface-water extent is relatively stable "
            f"({pct:+.2f}% change)."
        )

    # --------------------------------------------------------
    # CSV
    # --------------------------------------------------------

    html(
        '<div class="panel-title" style="margin-top:30px;">'
        '📥 Water Data Export'
        '</div>'
    )

    export = yearly.merge(
        rain,
        on="Year",
        how="left"
    )

    export["Change_from_Start_%"] = (
        (
            export["Water_Area_km2"] - start_area
        )
        / start_area
        * 100
        if start_area
        else 0
    )

    export["Permanent_Water_km2"] = permanent_area
    export["Seasonal_Water_km2"] = seasonal_area

    st.download_button(
        "📥 DOWNLOAD WATER CSV",
        data=export.to_csv(
            index=False
        ).encode("utf-8"),
        file_name=(
            f"EKO_Water_{district}_"
            f"{from_year}_{to_year}.csv"
        ),
        mime="text/csv",
        use_container_width=True
    )





# ============================================================
# MAP LOCATION / ORIENTATION HELPERS
# ============================================================

def add_map_orientation(m, district_name, region, subtitle="Analysis Area"):
    """Add district outline, district label, north arrow and map controls."""
    try:
        boundary = ee.FeatureCollection(
            "FAO/GAUL/2015/level2"
        ).filter(
            ee.Filter.eq("ADM2_NAME", district_name)
        )

        boundary_style = {
            "color": "#ffffff",
            "weight": 2,
            "fillColor": "#ffffff",
            "fillOpacity": 0.02
        }

        boundary_info = boundary.getInfo()

        if boundary_info.get("features"):
            folium.GeoJson(
                boundary_info,
                name=f"{district_name} boundary",
                style_function=lambda feature: boundary_style
            ).add_to(m)

    except Exception:
        pass

    north = """
    <div style="
        position:fixed; z-index:9998; right:18px; top:18px;
        width:42px; height:52px; border-radius:12px;
        background:rgba(2,8,7,.90);
        border:1px solid rgba(255,255,255,.28);
        color:#ffffff; text-align:center;
        font-family:Arial,sans-serif; font-size:12px;
        padding-top:5px; box-shadow:0 8px 22px rgba(0,0,0,.22);">
        <b style="font-size:20px;">↑</b><br><b>N</b>
    </div>
    """

    m.get_root().html.add_child(
        folium.Element(north)
    )

    badge = f"""
    <div style="
        position:fixed; z-index:9998; left:18px; top:18px;
        max-width:320px; padding:9px 13px; border-radius:12px;
        background:rgba(2,8,7,.90);
        border:1px solid rgba(255,255,255,.22);
        color:#f8fafc; font-family:Arial,sans-serif;
        font-size:12px; box-shadow:0 8px 22px rgba(0,0,0,.22);">
        <b>📍 {district_name} District</b><br>
        <span style="opacity:.75;">{subtitle}</span>
    </div>
    """

    m.get_root().html.add_child(
        folium.Element(badge)
    )

    try:
        from folium.plugins import MeasureControl
        MeasureControl(
            position="bottomright",
            primary_length_unit="kilometers",
            secondary_length_unit="meters"
        ).add_to(m)
    except Exception:
        pass

    return m


def render_location_info(
    district_name,
    from_year,
    to_year,
    analysis_name
):
    html(
        f"""
        <div class="eko-location-info">
            <div class="eko-location-title">
                📍 {district_name} District, Tamil Nadu
            </div>
            <div class="eko-location-meta">
                <span>🗺️ {analysis_name}</span>
                <span>📅 {from_year} → {to_year}</span>
                <span>🧭 North ↑</span>
                <span>📏 Scale available on map</span>
            </div>
            <div class="eko-location-note">
                The white outline marks the selected district.
                Use the legend below to interpret the map colors.
            </div>
        </div>
        """
    )


# ============================================================
# EKO MAP LEGENDS
# ============================================================

def add_eko_legend(m, title, items, border_color):
    # Kept as a map metadata helper. The visible legend is rendered BELOW
    # each map in the Streamlit dashboard, so it never covers the map.
    return m


def render_eko_legend(title, items, border_color):
    rows = "".join(
        f"<span><i class='dot' style='background:{color}'></i>{label}</span>"
        for color, label in items
    )

    html(
        f"""
        <div class="eko-map-legend-below"
             style="border-color:{border_color};">
            <div class="eko-legend-title">{title}</div>
            <div class="eko-legend-grid">{rows}</div>
        </div>
        """
    )


FOREST_LEGEND_ITEMS = [
    ("#166534", "Healthy / dense vegetation"),
    ("#84cc16", "Moderate vegetation"),
    ("#f59e0b", "Vegetation stress"),
    ("#ef4444", "Significant deterioration"),
    ("#64748b", "No data / outside analysis"),
]

WATER_EXTENT_LEGEND_ITEMS = [
    ("#2563eb", "Detected surface water"),
    ("#64748b", "Non-water / background"),
]

WATER_CHANGE_LEGEND_ITEMS = [
    ("#ef4444", "Water lost"),
    ("#64748b", "Stable"),
    ("#38bdf8", "Water gained"),
]

WATER_PERSISTENCE_LEGEND_ITEMS = [
    ("#2563eb", "Permanent water • 10–12 months"),
    ("#22d3ee", "Seasonal water • 1–9 months"),
]

LAND_LEGEND_ITEMS = [
    ("#2563eb", "Water"),
    ("#166534", "Trees"),
    ("#84cc16", "Grass"),
    ("#22c55e", "Flooded vegetation"),
    ("#eab308", "Cropland"),
    ("#a855f7", "Shrub / Scrub"),
    ("#ef4444", "Built-up"),
    ("#d6b27c", "Bare / Sparse"),
    ("#e5e7eb", "Snow / Ice"),
]


def forest_legend(m):
    return add_eko_legend(
        m,
        "🎨 FOREST MAP COLORS",
        [
            ("#166534", "Healthy / dense vegetation"),
            ("#84cc16", "Moderate vegetation"),
            ("#f59e0b", "Vegetation stress"),
            ("#ef4444", "Significant deterioration"),
            ("#64748b", "No data / outside analysis"),
        ],
        "rgba(52,211,153,.40)"
    )


def water_legend(m, kind="extent"):
    if kind == "change":
        items = [
            ("#ef4444", "Water lost"),
            ("#64748b", "Stable"),
            ("#38bdf8", "Water gained"),
        ]
        title = "🎨 WATER CHANGE COLORS"
    elif kind == "persistence":
        items = [
            ("#2563eb", "Permanent • 10–12 months"),
            ("#22d3ee", "Seasonal • 1–9 months"),
        ]
        title = "🎨 WATER PERSISTENCE COLORS"
    else:
        items = [
            ("#2563eb", "Detected surface water"),
            ("#64748b", "Non-water / background"),
        ]
        title = "🎨 WATER MAP COLORS"

    return add_eko_legend(
        m,
        title,
        items,
        "rgba(96,165,250,.42)"
    )


def land_legend(m):
    return add_eko_legend(
        m,
        "🎨 LAND-COVER COLORS",
        [
            ("#2563eb", "Water"),
            ("#166534", "Trees"),
            ("#84cc16", "Grass"),
            ("#22c55e", "Flooded vegetation"),
            ("#eab308", "Cropland"),
            ("#a855f7", "Shrub / Scrub"),
            ("#ef4444", "Built-up"),
            ("#d6b27c", "Bare / Sparse"),
            ("#e5e7eb", "Snow / Ice"),
        ],
        "rgba(245,158,11,.44)"
    )


# ============================================================
# LAND MANAGEMENT MODULE
# ============================================================

LAND_CLASSES = {
    0: "Water",
    1: "Trees",
    2: "Grass",
    3: "Flooded Vegetation",
    4: "Crops",
    5: "Shrub/Scrub",
    6: "Built-up",
    7: "Bare/Sparse",
    8: "Snow/Ice",
    9: "Clouds"
}

LAND_PALETTE = [
    "2563eb",  # water
    "166534",  # trees
    "84cc16",  # grass
    "22c55e",  # flooded vegetation
    "eab308",  # crops
    "a855f7",  # shrub
    "ef4444",  # built-up
    "d6b27c",  # bare
    "e5e7eb",  # snow/ice
    "94a3b8"   # clouds
]


def get_land_region(district_name):
    return _get_tn_district_feature(district_name).geometry()


def get_land_image(region, year):
    """Annual Dynamic World dominant land-cover class."""
    start = ee.Date.fromYMD(int(year), 1, 1)
    end = ee.Date.fromYMD(int(year) + 1, 1, 1)

    dw = (
        ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1")
        .filterBounds(region)
        .filterDate(start, end)
    )

    # Use the highest-probability class per pixel for the year.
    probabilities = dw.select([
        "water",
        "trees",
        "grass",
        "flooded_vegetation",
        "crops",
        "shrub_and_scrub",
        "built",
        "bare",
        "snow_and_ice"
    ]).mean()

    return (
        probabilities
        .toArray()
        .arrayArgmax()
        .arrayGet([0])
        .add(0)
        .toInt8()
        .clip(region)
        .rename("Land_Class")
    )


def get_land_map(region, year):
    """
    Map Dynamic World probability bands to the standard class IDs.
    The class IDs match the displayed LAND_CLASSES dictionary.
    """
    start = ee.Date.fromYMD(int(year), 1, 1)
    end = ee.Date.fromYMD(int(year) + 1, 1, 1)

    collection = (
        ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1")
        .filterBounds(region)
        .filterDate(start, end)
    )

    probs = collection.select([
        "water",
        "trees",
        "grass",
        "flooded_vegetation",
        "crops",
        "shrub_and_scrub",
        "built",
        "bare",
        "snow_and_ice"
    ]).mean()

    return (
        probs
        .toArray()
        .arrayArgmax()
        .arrayGet([0])
        .toInt8()
        .clip(region)
        .rename("Land_Class")
    )


def _land_area_feature(region, year):
    image = get_land_map(region, year)

    # Calculate all classes in one grouped server-side reducer.
    area_image = ee.Image.pixelArea().divide(1e6).addBands(image)

    grouped = (
        area_image
        .reduceRegion(
            reducer=ee.Reducer.sum().group(
                groupField=1,
                groupName="class"
            ),
            geometry=region,
            scale=10,
            maxPixels=1e9,
            bestEffort=True,
            tileScale=4
        )
        .get("groups")
    )

    return ee.Feature(
        None,
        {
            "Year": int(year),
            "groups": ee.List(
                ee.Algorithms.If(
                    grouped,
                    grouped,
                    []
                )
            )
        }
    )


@st.cache_data(ttl=1800, show_spinner=False)
def get_land_yearly_distribution(
    district_name,
    from_year,
    to_year
):
    region = get_land_region(district_name)

    features = ee.FeatureCollection([
        _land_area_feature(region, year)
        for year in range(
            int(from_year),
            int(to_year) + 1
        )
    ])

    raw = features.getInfo().get("features", [])
    records = []

    for feature in raw:
        props = feature.get("properties", {})
        year = int(props.get("Year"))
        groups = props.get("groups", [])

        row = {"Year": year}

        for item in groups:
            class_id = int(item.get("class", -1))
            area = float(item.get("sum", 0) or 0)

            if class_id in LAND_CLASSES:
                row[LAND_CLASSES[class_id]] = area

        records.append(row)

    df = pd.DataFrame(records)

    for name in LAND_CLASSES.values():
        if name not in df.columns:
            df[name] = 0.0

    if not df.empty:
        ordered = ["Year"] + list(LAND_CLASSES.values())
        df = df[ordered].fillna(0.0)

    return df


def create_land_map(
    district_name,
    year
):
    region = get_land_region(district_name)

    image = get_land_map(
        region,
        year
    )

    map_data = image.getMapId({
        "min": 0,
        "max": 8,
        "palette": LAND_PALETTE[:9]
    })

    center = (
        region
        .centroid()
        .coordinates()
        .getInfo()
    )

    m = folium.Map(
        location=[
            float(center[1]),
            float(center[0])
        ],
        zoom_start=10,
        control_scale=True,
        scrollWheelZoom=True
    )

    folium.TileLayer(
        tiles=map_data["tile_fetcher"].url_format,
        attr="Google Earth Engine • Dynamic World",
        name=f"{year} Land Cover",
        overlay=True,
        control=False
    ).add_to(m)

    labels = [
        ("2563eb", "Water"),
        ("166534", "Trees"),
        ("84cc16", "Grass"),
        ("22c55e", "Flooded vegetation"),
        ("eab308", "Crops"),
        ("a855f7", "Shrub/Scrub"),
        ("ef4444", "Built-up"),
        ("d6b27c", "Bare/Sparse"),
        ("e5e7eb", "Snow/Ice"),
    ]

    legend_items = "".join(
        f"<span style='display:inline-block;margin:3px 8px 3px 0;'>"
        f"<i style='display:inline-block;width:12px;height:12px;"
        f"border-radius:3px;background:#{color};margin-right:5px;'></i>"
        f"{label}</span>"
        for color, label in labels
    )

    legend = f"""
    <div style="
        position:fixed; z-index:9999; left:18px; bottom:18px;
        max-width:330px; background:rgba(17,12,5,.94);
        border:1px solid rgba(245,158,11,.45);
        border-radius:14px; padding:11px 13px;
        color:#f8fafc; font-family:Arial; font-size:11px;">
        <b style="color:#fbbf24;">🌾 LAND COVER • {year}</b><br>
        {legend_items}
    </div>
    """

    m.get_root().html.add_child(
        folium.Element(legend)
    )

    land_legend(m)
    add_map_orientation(m, district_name, region, f"Land cover • {year}")
    return m


def create_land_before_after_map(
    district_name,
    from_year,
    to_year
):
    region = get_land_region(district_name)

    vis = {
        "min": 0,
        "max": 8,
        "palette": LAND_PALETTE[:9]
    }

    before = get_land_map(
        region,
        from_year
    ).getMapId(vis)

    after = get_land_map(
        region,
        to_year
    ).getMapId(vis)

    center = (
        region
        .centroid()
        .coordinates()
        .getInfo()
    )

    m = folium.Map(
        location=[
            float(center[1]),
            float(center[0])
        ],
        zoom_start=10,
        control_scale=True,
        scrollWheelZoom=True
    )

    left = folium.TileLayer(
        tiles=before["tile_fetcher"].url_format,
        attr="Google Earth Engine • Dynamic World",
        name=f"{from_year} Land",
        overlay=True,
        control=False
    ).add_to(m)

    right = folium.TileLayer(
        tiles=after["tile_fetcher"].url_format,
        attr="Google Earth Engine • Dynamic World",
        name=f"{to_year} Land",
        overlay=True,
        control=False
    ).add_to(m)

    FixedSideBySideLayers(
        left,
        right
    ).add_to(m)

    legend = (
        "<div style='position:fixed;z-index:9999;"
        "left:50%;bottom:18px;transform:translateX(-50%);"
        "background:rgba(17,12,5,.94);"
        "border:1px solid rgba(245,158,11,.45);"
        "border-radius:12px;padding:9px 15px;"
        "color:#f8fafc;font-family:Arial;font-size:12px'>"
        f"<b style='color:#fbbf24'>◀ {from_year}</b>"
        "&nbsp;|&nbsp;"
        f"<b style='color:#f59e0b'>{to_year} ▶</b>"
        "&nbsp;•&nbsp;LAND COVER</div>"
    )

    m.get_root().html.add_child(
        folium.Element(legend)
    )

    land_legend(m)
    add_map_orientation(m, district_name, region, f"Land comparison • {from_year} → {to_year}")
    return m


def create_land_conversion_map(
    district_name,
    from_year,
    to_year
):
    """
    Pixel-level land-cover conversion.
    A pixel is shown only when its dominant class changes.
    """
    region = get_land_region(district_name)

    before = get_land_map(
        region,
        from_year
    )

    after = get_land_map(
        region,
        to_year
    )

    changed = before.neq(after)

    # Encode transition as:
    # previous_class * 10 + current_class.
    transition = (
        before
        .multiply(10)
        .add(after)
        .updateMask(changed)
        .rename("Transition")
        .clip(region)
    )

    # A categorical colour palette for the most common conversions.
    # Unknown/less-common transitions remain transparent.
    transition_colors = [
        "ef4444", "f97316", "eab308", "84cc16",
        "22c55e", "14b8a6", "06b6d4", "3b82f6",
        "6366f1", "8b5cf6", "a855f7", "ec4899"
    ]

    # Visualize changed pixels using a stable hash-like class band.
    visual = (
        transition
        .mod(len(transition_colors))
    )

    map_data = visual.getMapId({
        "min": 0,
        "max": len(transition_colors) - 1,
        "palette": transition_colors
    })

    center = (
        region
        .centroid()
        .coordinates()
        .getInfo()
    )

    m = folium.Map(
        location=[
            float(center[1]),
            float(center[0])
        ],
        zoom_start=10,
        control_scale=True,
        scrollWheelZoom=True
    )

    folium.TileLayer(
        tiles=map_data["tile_fetcher"].url_format,
        attr="Google Earth Engine • Dynamic World",
        name="Land Conversion",
        overlay=True,
        control=False
    ).add_to(m)

    html_legend = f"""
    <div style="
        position:fixed;z-index:9999;left:18px;bottom:18px;
        background:rgba(17,12,5,.94);
        border:1px solid rgba(245,158,11,.45);
        border-radius:14px;padding:12px 14px;
        color:#f8fafc;font-family:Arial;font-size:11px;
        max-width:300px;">
        <b style="color:#fbbf24;">
            🔄 LAND CONVERSION • {from_year} → {to_year}
        </b><br>
        <span style="opacity:.8;">
            Highlighted pixels indicate a dominant land-cover
            class change. The class-to-class table below identifies
            the major conversions.
        </span>
    </div>
    """

    m.get_root().html.add_child(
        folium.Element(html_legend)
    )

    land_legend(m)
    add_map_orientation(m, district_name, region, f"Land conversion • {from_year} → {to_year}")
    return m


@st.cache_data(ttl=1800, show_spinner=False)
def get_land_conversion_summary(
    district_name,
    from_year,
    to_year
):
    """
    Calculate class-to-class conversion areas in one grouped
    Earth Engine reduction.
    """
    region = get_land_region(district_name)

    before = get_land_map(
        region,
        from_year
    )

    after = get_land_map(
        region,
        to_year
    )

    transition = (
        before
        .multiply(10)
        .add(after)
        .rename("Transition")
    )

    area = ee.Image.pixelArea().divide(1e6)

    grouped = (
        area
        .addBands(transition)
        .reduceRegion(
            reducer=ee.Reducer.sum().group(
                groupField=1,
                groupName="transition"
            ),
            geometry=region,
            scale=10,
            maxPixels=1e9,
            bestEffort=True,
            tileScale=4
        )
        .get("groups")
    )

    groups = ee.List(
        ee.Algorithms.If(
            grouped,
            grouped,
            []
        )
    ).getInfo()

    rows = []

    for item in groups:
        transition_id = int(
            item.get("transition", -1)
        )

        area_km2 = float(
            item.get("sum", 0) or 0
        )

        old_class = transition_id // 10
        new_class = transition_id % 10

        if (
            old_class in LAND_CLASSES
            and new_class in LAND_CLASSES
            and old_class != new_class
        ):
            rows.append({
                "From_Class": LAND_CLASSES[old_class],
                "To_Class": LAND_CLASSES[new_class],
                "Area_km2": area_km2
            })

    if not rows:
        return pd.DataFrame(
            columns=[
                "From_Class",
                "To_Class",
                "Area_km2"
            ]
        )

    return (
        pd.DataFrame(rows)
        .sort_values(
            "Area_km2",
            ascending=False
        )
        .reset_index(drop=True)
    )


def get_land_recommendations(
    distribution,
    conversions
):
    """
    Conservative decision-support suggestions.
    These are not automatic land-use approvals.
    """
    recommendations = []

    if distribution is not None and not distribution.empty:
        latest = distribution.iloc[-1]

        if latest.get("Bare/Sparse", 0) > 0:
            recommendations.append(
                (
                    "🏜️ Bare / sparse land",
                    "Consider ecological restoration, "
                    "soil-conservation or suitable vegetation "
                    "options only after soil, water and field assessment."
                )
            )

        if latest.get("Crops", 0) > 0:
            recommendations.append(
                (
                    "🌾 Cropland",
                    "Support sustainable agricultural practices "
                    "and soil/water conservation where appropriate."
                )
            )

        if latest.get("Trees", 0) > 0:
            recommendations.append(
                (
                    "🌲 Tree cover",
                    "Prioritize conservation and avoid unnecessary "
                    "land conversion; verify sensitive areas locally."
                )
            )

        if latest.get("Built-up", 0) > 0:
            recommendations.append(
                (
                    "🏘️ Built-up land",
                    "Review development pressure and environmental "
                    "planning requirements before further conversion."
                )
            )

        if latest.get("Water", 0) > 0:
            recommendations.append(
                (
                    "💧 Water",
                    "Protect water bodies and surrounding catchment "
                    "conditions; verify local buffer requirements."
                )
            )

    if conversions is not None and not conversions.empty:
        top = conversions.iloc[0]

        recommendations.append(
            (
                "🔄 Land-cover conversion",
                f"Major detected conversion: "
                f"{top['From_Class']} → {top['To_Class']}. "
                "Field verification and local records should be "
                "reviewed before any land-use decision."
            )
        )

    if not recommendations:
        recommendations.append(
            (
                "📍 Field verification",
                "Use local records and field assessment before "
                "making a land-use or conservation decision."
            )
        )

    return recommendations


def show_land_dashboard():

    district = st.session_state.district
    from_year = st.session_state.from_year
    to_year = st.session_state.year

    html(
        f"""
        <div class="dashboard-header land-dashboard-header">
            <div class="dashboard-kicker">
                EKO LAND INTELLIGENCE
            </div>
            <div class="dashboard-title">
                🌾 Land Management
            </div>
            <div class="dashboard-subtitle">
                📍 <b>{district}</b>
                &nbsp;|&nbsp;
                📅 <b>{from_year} → {to_year}</b>
            </div>
        </div>
        """
    )

    if st.button(
        "← BACK TO EKO HOME",
        key="land_back_home"
    ):
        st.session_state.page = "home"
        st.session_state.module = "land"
        st.rerun()

    with st.spinner(
        "Loading land-cover history..."
    ):
        distribution = get_land_yearly_distribution(
            district,
            from_year,
            to_year
        )

    with st.spinner(
        "Calculating land-cover conversions..."
    ):
        conversions = get_land_conversion_summary(
            district,
            from_year,
            to_year
        )

    # --------------------------------------------------------
    # SUMMARY
    # --------------------------------------------------------

    latest = (
        distribution.iloc[-1]
        if not distribution.empty
        else None
    )

    previous = (
        distribution.iloc[0]
        if not distribution.empty
        else None
    )

    if latest is not None:
        latest_nonzero = [
            (name, float(latest[name]))
            for name in LAND_CLASSES.values()
            if float(latest.get(name, 0)) > 0
        ]

        latest_nonzero.sort(
            key=lambda x: x[1],
            reverse=True
        )

    html(
        """
        <div class="panel-title" style="margin-top:28px;">
            📊 Current Land-Cover Summary
        </div>
        """
    )

    if latest is not None:
        top_cols = st.columns(
            min(4, max(1, len(latest_nonzero)))
        )

        for i, (name, area) in enumerate(
            latest_nonzero[:4]
        ):
            with top_cols[i]:
                st.metric(
                    name,
                    f"{area:.2f} km²"
                )

    # --------------------------------------------------------
    # LAND COVER MAP
    # --------------------------------------------------------

    html(
        f"""
        <div class="panel-title" style="margin-top:30px;">
            🗺️ Land-Cover Map • {to_year}
        </div>
        """
    )

    try:
        folium_static(
            create_land_map(
                district,
                to_year
            ),
            width=None,
            height=560
        )

        render_eko_legend(
            "🎨 LAND COVER — WHAT THE COLORS MEAN",
            LAND_LEGEND_ITEMS,
            "rgba(245,158,11,.48)"
        )

        render_location_info(
            district,
            from_year,
            to_year,
            "Land cover"
        )

    except Exception as e:
        st.error(
            "The land-cover map could not be loaded."
        )
        st.caption(str(e))

    # --------------------------------------------------------
    # BEFORE / AFTER
    # --------------------------------------------------------

    html(
        f"""
        <div class="panel-title" style="margin-top:30px;">
            🔄 Before / After Land-Cover Comparison
        </div>
        <div class="comparison-slider-intro">
            Drag the divider to compare {from_year} and {to_year}.
        </div>
        """
    )

    try:
        folium_static(
            create_land_before_after_map(
                district,
                from_year,
                to_year
            ),
            width=None,
            height=560
        )

        render_eko_legend(
            "🎨 BEFORE / AFTER LAND COVER — WHAT THE COLORS MEAN",
            LAND_LEGEND_ITEMS,
            "rgba(245,158,11,.48)"
        )

        render_location_info(
            district,
            from_year,
            to_year,
            "Before / after land cover"
        )

    except Exception as e:
        st.error(
            "The land before/after map could not be loaded."
        )
        st.caption(str(e))

    # --------------------------------------------------------
    # CONVERSION MAP
    # --------------------------------------------------------

    html(
        f"""
        <div class="panel-title" style="margin-top:30px;">
            🗺️ Land-Conversion Map
        </div>
        <div class="comparison-slider-intro">
            Shows pixels whose dominant land-cover class changed
            between {from_year} and {to_year}.
        </div>
        """
    )

    try:
        folium_static(
            create_land_conversion_map(
                district,
                from_year,
                to_year
            ),
            width=None,
            height=500
        )

        render_eko_legend(
            "🎨 LAND CONVERSION — WHAT THE COLORS MEAN",
            LAND_LEGEND_ITEMS,
            "rgba(245,158,11,.48)"
        )

        render_location_info(
            district,
            from_year,
            to_year,
            "Land conversion"
        )

    except Exception as e:
        st.error(
            "The land conversion map could not be loaded."
        )
        st.caption(str(e))

    # --------------------------------------------------------
    # CONVERSION TABLE
    # --------------------------------------------------------

    html(
        """
        <div class="panel-title" style="margin-top:30px;">
            🔁 Major Land-Cover Conversions
        </div>
        """
    )

    if conversions.empty:
        st.info(
            "No class-to-class conversions were detected "
            "in the selected comparison."
        )
    else:
        st.dataframe(
            conversions.head(15),
            use_container_width=True,
            hide_index=True
        )

    # --------------------------------------------------------
    # YEARLY LAND TREND
    # --------------------------------------------------------

    html(
        """
        <div class="panel-title" style="margin-top:30px;">
            📈 Year-by-Year Land-Cover Trend
        </div>
        <div class="comparison-slider-intro">
            Every year in the selected range is included.
        </div>
        """
    )

    if not distribution.empty:
        chart_df = distribution.set_index("Year")

        chart_classes = [
            "Trees",
            "Crops",
            "Grass",
            "Shrub/Scrub",
            "Built-up",
            "Bare/Sparse",
            "Water"
        ]

        available = [
            c for c in chart_classes
            if c in chart_df.columns
        ]

        st.line_chart(
            chart_df[available],
            use_container_width=True,
            height=390
        )

    # --------------------------------------------------------
    # LAND-USE SUGGESTIONS
    # --------------------------------------------------------

    html(
        """
        <div class="panel-title" style="margin-top:30px;">
            💡 EKO Suggested Land-Management Actions
        </div>
        <div class="comparison-slider-intro">
            Decision-support suggestions only. They are not land-use
            approvals and should be verified with local conditions,
            regulations, soil/water information and field assessment.
        </div>
        """
    )

    for title, suggestion in get_land_recommendations(
        distribution,
        conversions
    ):
        st.info(
            f"**{title}**  \n{suggestion}"
        )

    # --------------------------------------------------------
    # LAND STATUS
    # --------------------------------------------------------

    total_changed = (
        float(conversions["Area_km2"].sum())
        if not conversions.empty
        else 0.0
    )

    html(
        """
        <div class="panel-title" style="margin-top:30px;">
            ⚠️ Land-Change Status
        </div>
        """
    )

    if total_changed == 0:
        st.success(
            "No detected class-to-class land-cover conversion "
            "in the selected comparison."
        )
    elif latest is not None and previous is not None:
        total_area = sum(
            float(latest.get(c, 0))
            for c in LAND_CLASSES.values()
        )

        changed_pct = (
            total_changed / total_area * 100
            if total_area
            else 0
        )

        if changed_pct >= 20:
            st.error(
                f"Significant land-cover change detected "
                f"({changed_pct:.1f}% of mapped area)."
            )
        elif changed_pct >= 5:
            st.warning(
                f"Moderate land-cover change detected "
                f"({changed_pct:.1f}% of mapped area)."
            )
        else:
            st.success(
                f"Land cover is relatively stable; "
                f"detected conversion is about {changed_pct:.1f}% "
                "of the mapped area."
            )

    # --------------------------------------------------------
    # CSV
    # --------------------------------------------------------

    html(
        """
        <div class="panel-title" style="margin-top:30px;">
            📥 Land Data Export
        </div>
        """
    )

    csv = distribution.copy()

    if not conversions.empty:
        conversion_csv = conversions.copy()
        conversion_csv["From_Class"] = (
            conversion_csv["From_Class"]
            .astype(str)
        )
        conversion_csv["To_Class"] = (
            conversion_csv["To_Class"]
            .astype(str)
        )

        # Keep the yearly table and conversion table separate in one CSV
        # by providing a clean yearly export; the conversion table is shown
        # above and can be copied independently.
    else:
        conversion_csv = pd.DataFrame(
            columns=[
                "From_Class",
                "To_Class",
                "Area_km2"
            ]
        )

    csv_bytes = csv.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "📥 DOWNLOAD LAND COVER CSV",
        data=csv_bytes,
        file_name=(
            f"EKO_Land_{district}_"
            f"{from_year}_{to_year}.csv"
        ),
        mime="text/csv",
        use_container_width=True
    )



# ============================================================
# PAGE ROUTER
# ============================================================

if st.session_state.page == "home":

    show_home()

elif st.session_state.page == "forest_select":

    show_resource_selection("forest")

elif st.session_state.page == "water_select":

    show_resource_selection("water")

elif st.session_state.page == "water":

    show_water_dashboard()

elif st.session_state.page == "land_select":

    show_resource_selection("land")

elif st.session_state.page == "land":

    show_land_dashboard()

else:

    # Existing Forest prediction/analysis dashboard.
    show_dashboard()
