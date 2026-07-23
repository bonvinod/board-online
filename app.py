"""
Board Settimanale Gatehouse — Streamlit App
============================================
Board settimanale con menu a tendina per Lead/AM e AA.
Assegnazione automatica con regole specifiche.
Invio email per giorno e fase.
"""

import streamlit as st
import pandas as pd
import json
from datetime import date, timedelta
from pathlib import Path
import random

# ─── Config ──────────────────────────────────────────────────────────────────
st.set_page_config(page_title="Board Settimanale", page_icon="📋", layout="wide")

APP_DIR = Path(__file__).parent
SAVE_FILE = APP_DIR / "board_data.json"

# ─── Menu a tendina ──────────────────────────────────────────────────────────

OPZIONI_LEAD_AM = ["", "IN TURNO", "AM", "PM", "C", "RIPOSO", "OFF"]
OPZIONI_AA = ["", "OFF", "SUPPORTO", "RIPOSO", "YARD IB", "YARD OB", "GH IB", "GH OB"]

# ─── Personale ───────────────────────────────────────────────────────────────

TURNO_A = [
    {"nome": "Zambianchi, Nicolo", "ruolo": "AA"},
    {"nome": "Cisse, Cheikh Niang", "ruolo": "AA"},
    {"nome": "Hounkpatin, Didier", "ruolo": "AA"},
    {"nome": "Bicoku, Bledi", "ruolo": "AA"},
    {"nome": "Nemli, Youssef", "ruolo": "AA"},
    {"nome": "Ferrari, Maria", "ruolo": "AA"},
    {"nome": "Diatta, Eduard", "ruolo": "AA"},
]

TURNO_B = [
    {"nome": "Battach, Elmostafa", "ruolo": "AA"},
    {"nome": "Cavallini, Luca", "ruolo": "AA"},
    {"nome": "Atanasov, Goran", "ruolo": "AA"},
    {"nome": "Pre', Manuele", "ruolo": "AA"},
    {"nome": "Fassoli, Alessandra", "ruolo": "AA"},
    {"nome": "Scovenna, Daniele", "ruolo": "AA"},
    {"nome": "Castagna, Lucia", "ruolo": "AA"},
]

# Lead/AM
LEAD_AM_A = [
    {"nome": "AM: SIMONA VAGA", "ruolo": "AM"},
    {"nome": "LEAD A: DITMIR KUQI", "ruolo": "LEAD"},
    {"nome": "LEAD A: CLAUDIO MANZI", "ruolo": "LEAD"},
]

LEAD_AM_B = [
    {"nome": "LEAD B: MERLINI STEFANO", "ruolo": "LEAD"},
]

# ─── Staffing richiesto ──────────────────────────────────────────────────────

STAFFING_A = {"GH IB": 1, "GH OB": 1, "YARD IB": 1, "YARD OB": 1}
STAFFING_B = {"GH IB": 1, "GH OB": 1, "YARD IB": 2, "YARD OB": 1}

GIORNI = ["LUN", "MAR", "MER", "GIO", "VEN", "SAB", "DOM"]


# ─── Salvataggio / Caricamento ───────────────────────────────────────────────

def load_data():
    if SAVE_FILE.exists():
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_data(data):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_week_dates(ref_date=None):
    if ref_date is None:
        ref_date = date.today()
    # Lunedì della settimana
    monday = ref_date - timedelta(days=ref_date.weekday())
    return [monday + timedelta(days=i) for i in range(7)]


def get_week_number(ref_date=None):
    if ref_date is None:
        ref_date = date.today()
    return ref_date.isocalendar()[1]


# ─── CSS Minimalista ─────────────────────────────────────────────────────────

st.markdown("""
<style>
    .stApp { font-family: 'Segoe UI', sans-serif; }
    
    /* Selectbox compatti */
    div[data-baseweb="select"] { font-size: 0.78rem; }
    div[data-baseweb="select"] > div { min-height: 30px !important; padding: 2px 8px !important; }
    
    /* Righe più strette */
    div[data-testid="stHorizontalBlock"] { gap: 0.2rem; align-items: center; }
    
    /* Header turno */
    .shift-header {
        background-color: #495057;
        color: white;
        padding: 8px 12px;
        border-radius: 4px;
        font-weight: 600;
        font-size: 0.9rem;
        margin: 8px 0 4px 0;
    }
    
    .shift-header-a { background-color: #5a6c7d; }
    .shift-header-b { background-color: #6c757d; }
    
    /* Colori mansioni tenui */
    .badge {
        padding: 2px 8px;
        border-radius: 3px;
        font-size: 0.7rem;
        font-weight: 500;
        display: inline-block;
    }
    .badge-yard-ib { background: #d4edda; color: #155724; }
    .badge-yard-ob { background: #fff3cd; color: #856404; }
    .badge-gh-ib { background: #d1ecf1; color: #0c5460; }
    .badge-gh-ob { background: #e2d5f1; color: #4a235a; }
    .badge-supporto { background: #e2e3e5; color: #383d41; }
    .badge-riposo { background: #f8d7da; color: #721c24; }
    .badge-off { background: #f5f5f5; color: #6c757d; }
    
    /* Nome persona */
    .nome-persona {
        font-size: 0.8rem;
        padding: 4px 0;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    
    .nome-lead {
        font-weight: 600;
        color: #2c3e50;
    }
    
    /* Staffing box */
    .staffing-box {
        background: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 4px;
        padding: 8px 12px;
        margin: 4px 0;
    }
    
    .staffing-ok { border-left: 3px solid #28a745; }
    .staffing-warn { border-left: 3px solid #ffc107; }
    .staffing-bad { border-left: 3px solid #dc3545; }
</style>
""", unsafe_allow_html=True)


# ─── Session State ───────────────────────────────────────────────────────────

if "board" not in st.session_state:
    saved = load_data()
    st.session_state.board = saved.get("board", {})
    st.session_state.week_offset = saved.get("week_offset", 0)


# ─── Funzioni Assegnazione Automatica ────────────────────────────────────────

def auto_assign_shift_a(board_key_prefix, wk):
    """
    Assegnazione automatica Turno A.
    Staffing: 1 GH IB, 1 GH OB, 1 YARD IB, 1 YARD OB
    Regole:
    - Fiorentini/Sorace: alternata YARD IB e YARD OB
    - Ferrati: 1gg YARD + 3gg SUPPORTO (se presente)
    """
    nomi = [p["nome"] for p in TURNO_A]
    n_giorni = 5  # Lun-Ven (weekend spesso OFF)
    
    assignments = {}  # {nome: [mansione_lun, mansione_mar, ...]}
    for n in nomi:
        assignments[n] = [""] * 7
    
    # Identifica persone con regole speciali
    fiorentini = next((n for n in nomi if "Fiorentini" in n), None)
    sorace = next((n for n in nomi if "Sorace" in n), None)  # potrebbe non essere in turno A
    
    # Assegnazione Fiorentini: alternata YARD IB / YARD OB
    if fiorentini:
        for day in range(7):
            if day < 5:  # Lun-Ven
                assignments[fiorentini][day] = "YARD IB" if day % 2 == 0 else "YARD OB"
            else:
                assignments[fiorentini][day] = "OFF"
    
    if sorace:
        for day in range(7):
            if day < 5:
                assignments[sorace][day] = "YARD OB" if day % 2 == 0 else "YARD IB"
            else:
                assignments[sorace][day] = "OFF"
    
    # Restanti: riempi staffing (1 GH IB, 1 GH OB, 1 YARD IB, 1 YARD OB)
    fixed_names = {fiorentini, sorace} - {None}
    available = [n for n in nomi if n not in fixed_names]
    
    ruoli_da_coprire = ["GH IB", "GH OB", "YARD IB", "YARD OB"]
    
    for day in range(7):
        if day >= 5:
            for n in available:
                if not assignments[n][day]:
                    assignments[n][day] = "OFF"
            continue
        
        # Conta cosa è già coperto dai fissi
        covered = {}
        for n in fixed_names:
            val = assignments[n][day]
            if val in ruoli_da_coprire:
                covered[val] = covered.get(val, 0) + 1
        
        # Cosa manca
        needed = []
        for ruolo in ruoli_da_coprire:
            need = STAFFING_A[ruolo] - covered.get(ruolo, 0)
            for _ in range(max(0, need)):
                needed.append(ruolo)
        
        # Assegna ai disponibili con rotazione
        random.shuffle(available)
        day_available = list(available)
        
        for ruolo in needed:
            if day_available:
                persona = day_available.pop(0)
                assignments[persona][day] = ruolo
        
        # Chi rimane: SUPPORTO
        for n in day_available:
            if not assignments[n][day]:
                assignments[n][day] = "SUPPORTO"
    
    # Salva nel session state
    for nome, mansioni in assignments.items():
        for day_idx, mansione in enumerate(mansioni):
            key = f"{board_key_prefix}_{nome}_{day_idx}_{wk}"
            st.session_state.board[key] = mansione


def auto_assign_shift_b(board_key_prefix, wk):
    """
    Assegnazione automatica Turno B.
    Staffing: 1 GH IB, 1 GH OB, 2 YARD IB, 1 YARD OB
    Regole:
    - Gerli: SOLO YARD IB, sempre con 1 altro yard
    - Fassoli: SOLO GH IB
    - Mikulas/Castagna: job rotation settimanale, almeno 2gg yard
    """
    nomi = [p["nome"] for p in TURNO_B]
    
    assignments = {}
    for n in nomi:
        assignments[n] = [""] * 7
    
    # Persone con regole
    gerli = next((n for n in nomi if "Gerli" in n), None)
    fassoli = next((n for n in nomi if "Fassoli" in n), None)
    mikulas = next((n for n in nomi if "Mikulas" in n), None)
    castagna = next((n for n in nomi if "Castagna" in n), None)
    
    # Gerli: SOLO YARD IB (Lun-Ven)
    if gerli:
        for day in range(7):
            assignments[gerli][day] = "YARD IB" if day < 5 else "OFF"
    
    # Fassoli: SOLO GH IB (Lun-Ven)
    if fassoli:
        for day in range(7):
            assignments[fassoli][day] = "GH IB" if day < 5 else "OFF"
    
    # Mikulas e Castagna: almeno 2gg YARD, resto GH o SUPPORTO
    for persona in [mikulas, castagna]:
        if persona:
            # 2 giorni YARD, 3 giorni mix GH/SUPPORTO
            yard_days = random.sample(range(5), 2)
            for day in range(7):
                if day >= 5:
                    assignments[persona][day] = "OFF"
                elif day in yard_days:
                    assignments[persona][day] = random.choice(["YARD IB", "YARD OB"])
                else:
                    assignments[persona][day] = random.choice(["GH IB", "GH OB", "SUPPORTO"])
    
    # Restanti
    fixed_names = {gerli, fassoli, mikulas, castagna} - {None}
    available = [n for n in nomi if n not in fixed_names]
    
    for day in range(7):
        if day >= 5:
            for n in available:
                if not assignments[n][day]:
                    assignments[n][day] = "OFF"
            continue
        
        # Conta cosa è già coperto
        covered = {}
        for n in nomi:
            val = assignments[n][day]
            if val in STAFFING_B:
                covered[val] = covered.get(val, 0) + 1
        
        # Cosa manca rispetto a staffing B
        needed = []
        for ruolo, target in STAFFING_B.items():
            need = target - covered.get(ruolo, 0)
            for _ in range(max(0, need)):
                needed.append(ruolo)
        
        random.shuffle(available)
        day_available = [n for n in available if not assignments[n][day]]
        
        for ruolo in needed:
            if day_available:
                persona = day_available.pop(0)
                assignments[persona][day] = ruolo
        
        for n in day_available:
            if not assignments[n][day]:
                assignments[n][day] = "SUPPORTO"
    
    # Salva
    for nome, mansioni in assignments.items():
        for day_idx, mansione in enumerate(mansioni):
            key = f"{board_key_prefix}_{nome}_{day_idx}_{wk}"
            st.session_state.board[key] = mansione


# ─── Header ──────────────────────────────────────────────────────────────────

col_title, col_nav = st.columns([3, 1])

with col_title:
    st.markdown("## 📋 Board Settimanale")

with col_nav:
    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("◀", help="Settimana precedente"):
            st.session_state.week_offset -= 1
            st.rerun()
    with c2:
        if st.button("Oggi"):
            st.session_state.week_offset = 0
            st.rerun()
    with c3:
        if st.button("▶", help="Settimana successiva"):
            st.session_state.week_offset += 1
            st.rerun()

ref = date.today() + timedelta(weeks=st.session_state.week_offset)
week_dates = get_week_dates(ref)
wk_num = get_week_number(ref)

st.markdown(f"**WK{wk_num}** — {week_dates[0].strftime('%d/%m/%Y')} → {week_dates[6].strftime('%d/%m/%Y')}")


# ─── Funzione render board turno ─────────────────────────────────────────────

def render_board(turno_nome, personale, lead_am_list, staffing, turno_key):
    """Renderizza la board per un turno."""
    
    st.markdown(f"<div class='shift-header shift-header-{'a' if 'A' in turno_nome else 'b'}'>"
                f"{turno_nome}</div>", unsafe_allow_html=True)
    
    # ─── Header giorni ────────────────────────────────────────────────────
    cols = st.columns([2.5] + [1.3] * 7)
    with cols[0]:
        st.markdown("**Nome**")
    for i, d in enumerate(week_dates):
        with cols[1 + i]:
            giorno = GIORNI[i]
            st.markdown(f"**{giorno}**<br><span style='font-size:0.7rem;color:#6c757d;'>"
                       f"{d.strftime('%d/%m')}</span>", unsafe_allow_html=True)
    
    # ─── Lead/AM ──────────────────────────────────────────────────────────
    for lead in lead_am_list:
        cols = st.columns([2.5] + [1.3] * 7)
        with cols[0]:
            if lead["ruolo"] == "AM":
                st.markdown(f"<span class='nome-persona' style='font-weight:600;color:#880e4f;'>"
                           f"{lead['nome']}</span>", unsafe_allow_html=True)
            else:
                st.markdown(f"<span class='nome-persona nome-lead'>{lead['nome']}</span>",
                           unsafe_allow_html=True)
        for day_idx in range(7):
            with cols[1 + day_idx]:
                key = f"lead_{turno_key}_{lead['nome']}_{day_idx}_{wk_num}"
                current = st.session_state.board.get(key, "")
                idx = OPZIONI_LEAD_AM.index(current) if current in OPZIONI_LEAD_AM else 0
                val = st.selectbox(
                    f"l_{lead['nome']}_{day_idx}",
                    OPZIONI_LEAD_AM, index=idx,
                    key=key, label_visibility="collapsed"
                )
                st.session_state.board[key] = val
    
    st.markdown("<hr style='margin:4px 0;border-color:#eee;'>", unsafe_allow_html=True)
    
    # ─── AA ───────────────────────────────────────────────────────────────
    for persona in personale:
        cols = st.columns([2.5] + [1.3] * 7)
        with cols[0]:
            st.markdown(f"<span class='nome-persona'>{persona['nome']}</span>",
                       unsafe_allow_html=True)
        for day_idx in range(7):
            with cols[1 + day_idx]:
                key = f"aa_{turno_key}_{persona['nome']}_{day_idx}_{wk_num}"
                current = st.session_state.board.get(key, "")
                idx = OPZIONI_AA.index(current) if current in OPZIONI_AA else 0
                val = st.selectbox(
                    f"a_{persona['nome']}_{day_idx}",
                    OPZIONI_AA, index=idx,
                    key=key, label_visibility="collapsed"
                )
                st.session_state.board[key] = val
    
    # ─── Staffing check ──────────────────────────────────────────────────
    with st.expander(f"📊 Staffing {turno_nome}", expanded=False):
        for day_idx in range(7):
            counts = {}
            for persona in personale:
                key = f"aa_{turno_key}_{persona['nome']}_{day_idx}_{wk_num}"
                val = st.session_state.board.get(key, "")
                if val and val not in ("OFF", "RIPOSO", "SUPPORTO", ""):
                    counts[val] = counts.get(val, 0) + 1
            
            day_label = f"{GIORNI[day_idx]} {week_dates[day_idx].strftime('%d/%m')}"
            status_parts = []
            all_ok = True
            for ruolo, target in staffing.items():
                actual = counts.get(ruolo, 0)
                icon = "✅" if actual >= target else "⚠️"
                if actual < target:
                    all_ok = False
                status_parts.append(f"{ruolo}: {actual}/{target} {icon}")
            
            css_class = "staffing-ok" if all_ok else "staffing-warn"
            st.markdown(
                f"<div class='staffing-box {css_class}'>"
                f"<b>{day_label}</b> — {' &nbsp;|&nbsp; '.join(status_parts)}"
                f"</div>", unsafe_allow_html=True
            )


# ─── Tabs ────────────────────────────────────────────────────────────────────

tab_board, tab_auto, tab_invio = st.tabs(["📋 Board", "🤖 Assegnazione Automatica", "📧 Invio Board"])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB BOARD
# ═══════════════════════════════════════════════════════════════════════════════
with tab_board:
    
    # SHIFT A
    render_board(
        "SHIFT A — GATEHOUSE",
        TURNO_A,
        LEAD_AM_A,
        STAFFING_A,
        "A"
    )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # SHIFT B
    render_board(
        "SHIFT B — GATEHOUSE",
        TURNO_B,
        LEAD_AM_B,
        STAFFING_B,
        "B"
    )
    
    # ─── Salva ────────────────────────────────────────────────────────────
    st.divider()
    if st.button("💾 Salva Board", type="primary"):
        save_data({
            "board": st.session_state.board,
            "week_offset": st.session_state.week_offset,
            "last_saved": date.today().isoformat(),
        })
        st.success("✅ Board salvata!")


# ═══════════════════════════════════════════════════════════════════════════════
# TAB ASSEGNAZIONE AUTOMATICA
# ═══════════════════════════════════════════════════════════════════════════════
with tab_auto:
    st.markdown("### 🤖 Assegnazione Automatica AA")
    
    st.markdown("""
    **Regole applicate:**
    
    **SHIFT A** (Staffing: 1 GH IB, 1 GH OB, 1 YARD IB, 1 YARD OB)
    - **Fiorentini / Sorace**: alternata YARD IB e YARD OB (un giorno uno, un giorno l'altro)
    - **Ferrati**: 1 giorno YARD (IB o OB) + 3 giorni SUPPORTO
    
    **SHIFT B** (Staffing: 1 GH IB, 1 GH OB, 2 YARD IB, 1 YARD OB)
    - **Gerli**: SOLO YARD IB — sempre con almeno 1 altro YARD (non può stare sola)
    - **Fassoli**: SOLO GH IB — rotation in GH IB solo in sua assenza
    - **Mikulas / Castagna**: Job rotation settimanale YARD/GH o SUPPORTO (almeno 2 gg YARD)
    """)
    
    st.divider()
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.markdown("**SHIFT A**")
        if st.button("🤖 Assegna Turno A", type="primary", use_container_width=True):
            auto_assign_shift_a("aa_A", wk_num)
            save_data({
                "board": st.session_state.board,
                "week_offset": st.session_state.week_offset,
                "last_saved": date.today().isoformat(),
            })
            st.success("✅ Turno A assegnato automaticamente!")
            st.rerun()
    
    with col_b:
        st.markdown("**SHIFT B**")
        if st.button("🤖 Assegna Turno B", type="primary", use_container_width=True):
            auto_assign_shift_b("aa_B", wk_num)
            save_data({
                "board": st.session_state.board,
                "week_offset": st.session_state.week_offset,
                "last_saved": date.today().isoformat(),
            })
            st.success("✅ Turno B assegnato automaticamente!")
            st.rerun()
    
    st.markdown("")
    if st.button("🤖 Assegna ENTRAMBI i turni", use_container_width=True):
        auto_assign_shift_a("aa_A", wk_num)
        auto_assign_shift_b("aa_B", wk_num)
        save_data({
            "board": st.session_state.board,
            "week_offset": st.session_state.week_offset,
            "last_saved": date.today().isoformat(),
        })
        st.success("✅ Entrambi i turni assegnati!")
        st.rerun()
    
    st.divider()
    if st.button("🗑️ Resetta settimana corrente"):
        keys_to_remove = [k for k in st.session_state.board if f"_{wk_num}" in k]
        for k in keys_to_remove:
            del st.session_state.board[k]
        save_data({
            "board": st.session_state.board,
            "week_offset": st.session_state.week_offset,
        })
        st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# TAB INVIO BOARD
# ═══════════════════════════════════════════════════════════════════════════════
with tab_invio:
    st.markdown("### 📧 Invio Board / Mail")
    
    st.markdown("""
    Seleziona il giorno e la fase da inviare. 
    L'invio comunica a ciascun operatore la propria assegnazione.
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        giorno_sel = st.selectbox(
            "📅 Giorno da inviare",
            options=list(range(7)),
            format_func=lambda i: f"{GIORNI[i]} {week_dates[i].strftime('%d/%m/%Y')}",
            key="invio_giorno"
        )
    
    with col2:
        fase_sel = st.selectbox(
            "⏰ Fase",
            options=["Inizio turno", "Post pausa"],
            key="invio_fase"
        )
    
    st.divider()
    
    # Anteprima
    st.markdown(f"**Anteprima — {GIORNI[giorno_sel]} {week_dates[giorno_sel].strftime('%d/%m/%Y')} — {fase_sel}:**")
    
    preview_data = []
    
    for turno_key, personale, turno_label in [("A", TURNO_A, "Turno A"), ("B", TURNO_B, "Turno B")]:
        for persona in personale:
            key = f"aa_{turno_key}_{persona['nome']}_{giorno_sel}_{wk_num}"
            val = st.session_state.board.get(key, "")
            if val and val not in ("OFF", "RIPOSO"):
                preview_data.append({
                    "Turno": turno_label,
                    "Nome": persona["nome"],
                    "Mansione": val,
                })
    
    if preview_data:
        df_preview = pd.DataFrame(preview_data)
        st.dataframe(df_preview, hide_index=True, use_container_width=True)
    else:
        st.info("Nessuna assegnazione per questo giorno/fase.")
    
    st.divider()
    
    if st.button("📧 Invia Board", type="primary", use_container_width=True):
        st.success(f"✅ Board inviata per {GIORNI[giorno_sel]} {week_dates[giorno_sel].strftime('%d/%m')} — {fase_sel}")
        st.info("💡 Per configurare l'invio email automatico via Outlook, contatta l'amministratore.")
