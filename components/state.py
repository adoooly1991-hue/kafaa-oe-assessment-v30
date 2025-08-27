
import streamlit as st, json, pathlib, datetime, glob

def ensure_dirs():
    pathlib.Path("exports").mkdir(parents=True, exist_ok=True)
    pathlib.Path("exports/workspaces").mkdir(parents=True, exist_ok=True)
    pathlib.Path("exports/images").mkdir(parents=True, exist_ok=True)

def jsonable(v):
    import json
    try: json.dumps(v); return True
    except Exception: return False

def save_ws(name:str):
    ensure_dirs()
    p = pathlib.Path("exports/workspaces")/f"{name}.json"
    data = {k:v for k,v in st.session_state.items() if jsonable(v)}
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(p)

def load_ws(name:str):
    p = pathlib.Path("exports/workspaces")/f"{name}.json"
    if p.exists():
        import json
        data = json.loads(p.read_text(encoding="utf-8"))
        for k,v in data.items():
            st.session_state[k]=v
        return True
    return False

def sidebar_ws():
    ensure_dirs()
    with st.sidebar:
        st.header("Workspace")
        name = st.text_input("Name", value=st.session_state.get("ws_name","workspace"), key="ws_name")
        c1,c2,c3 = st.columns(3)
        with c1:
            if st.button("💾 Save"):
                path = save_ws(name); st.success(f"Saved → {path}")
        with c2:
            if st.button("🔄 Load"):
                if load_ws(name): st.success("Loaded."); st.experimental_rerun()
                else: st.warning("No saved file.")
        with c3:
            if st.button("🗑 Reset"):
                for k in list(st.session_state.keys()):
                    if not k.startswith("_"):
                        del st.session_state[k]
                st.success("Cleared session.")

