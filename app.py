
import streamlit as st
import numpy as np

st.set_page_config(page_title="Peri-Endoscopic Hypoglycaemia Risk Calculator", layout="centered")

st.title("Peri-Endoscopic Hypoglycaemia Risk Calculator")
st.caption("Web-based nursing decision-support tool — formal version with study coefficients.")

st.markdown("""
**Instructions / 使用说明**
1) Enter patient variables below and click **Compute risk**.  
2) 模型系数已根据最终多因素Logistic回归表写入；若后续有更新，请联系研究团队替换。  
""")

with st.form("risk_form"):
    diagnosis = st.selectbox("Primary diagnosis / 原发诊断", [
        "Gallbladder/pancreatic disease (reference)",
        "Colonic lesion",
        "Gastric neoplasm",
        "Esophageal lesion",
        "Other diseases"
    ])
    dbp_cat = st.selectbox("Diastolic blood pressure category / 舒张压分组", [
        "< 90 mmHg (reference)",
        "90–100 mmHg",
        "101–110 mmHg",
        "> 110 mmHg"
    ])
    glucose = st.number_input("Serum glucose (mmol/L) / 血糖", 2.0, 30.0, 5.6, 0.1)
    bun = st.number_input("Blood urea nitrogen (mmol/L) / 尿素氮", 0.0, 40.0, 6.0, 0.1)
    hb = st.number_input("Hemoglobin (g/L) / 血红蛋白", 60, 200, 130, 1)
    lax = st.selectbox("Laxative use / 导泻剂使用", ["No / 否", "Yes / 是"])
    nrs = st.selectbox("NRS-2002 ≥ 3 (nutritional risk) / 营养风险", ["No / 否", "Yes / 是"])
    submitted = st.form_submit_button("Compute risk / 计算风险")

def logistic(x):
    return 1 / (1 + np.exp(-x))

COEF = {
  "intercept": -6.18,
  "dx_colon": -2.342,
  "dx_gastric": -3.267,
  "dx_esophageal": -1.344,
  "dx_other": -1.534,
  "lax_yes": 2.826,
  "dbp_cat2": 1.928,
  "dbp_cat3": 0.287,
  "dbp_cat4": -0.168,
  "bun": 0.101,
  "glucose": 0.074,
  "hb": 0.151,
  "nrs_yes": 5.46
}

def compute_logit(diagnosis, dbp_cat, glucose, bun, hb, lax, nrs):
    z = COEF["intercept"]
    z += COEF["glucose"] * float(glucose)
    z += COEF["bun"] * float(bun)
    z += COEF["hb"] * float(hb)
    if dbp_cat == "90–100 mmHg":
        z += COEF["dbp_cat2"]
    elif dbp_cat == "101–110 mmHg":
        z += COEF["dbp_cat3"]
    elif dbp_cat == "> 110 mmHg":
        z += COEF["dbp_cat4"]
    if "Yes" in lax:
        z += COEF["lax_yes"]
    if "Yes" in nrs:
        z += COEF["nrs_yes"]
    if diagnosis == "Colonic lesion":
        z += COEF["dx_colon"]
    elif diagnosis == "Gastric neoplasm":
        z += COEF["dx_gastric"]
    elif diagnosis == "Esophageal lesion":
        z += COEF["dx_esophageal"]
    elif diagnosis == "Other diseases":
        z += COEF["dx_other"]
    return z

def risk_tier(p):
    if p < 0.20:
        return "Low / 低风险", "例行监测；常规术前宣教与观察。"
    elif p < 0.50:
        return "Moderate / 中等风险", "加强术前/术后血糖监测；确保补液与碳水化合物支持；评估导泻耐受。"
    else:
        return "High / 高风险", "术前优化血糖并个体化肠道准备；考虑缩短禁食；密切动态监测与沟通。"

if submitted:
    z = compute_logit(diagnosis, dbp_cat, glucose, bun, hb, lax, nrs)
    prob = float(logistic(z))
    tier, advice = risk_tier(prob)
    st.subheader("Predicted probability / 预测概率: **{:.1%}**".format(prob))
    st.write("Risk tier / 风险等级: **{}**".format(tier))
    if "Low" in tier or "低风险" in tier:
        st.success(advice)
    elif "Moderate" in tier or "中等风险" in tier:
        st.warning(advice)
    else:
        st.error(advice)

st.markdown("---")
st.caption("Note: This app uses the finalized coefficients you provided. Replace here if your model updates later.")
