"""A web screen for the support case assistant. Run with: streamlit run app.py"""
import hmac
import os

import streamlit as st

# Online, keys come from Streamlit's Secrets box. Copy them into environment variables,
# which the rest of the code reads. On your Mac your export lines already do this.
try:
    for name, value in st.secrets.items():
        os.environ.setdefault(name, str(value))
except FileNotFoundError:
    pass  # no secrets file, which is normal when running locally

st.title("Support Case Assistant")

# Password gate. Nothing below this block runs until the password is right.
expected = os.environ.get("APP_PASSWORD")
if not expected:
    st.error("APP_PASSWORD is not set, so the app is locked.")
    st.stop()

if not st.session_state.get("signed_in"):
    with st.form("login"):
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in")
    if submitted and hmac.compare_digest(password.encode(), expected.encode()):
        st.session_state.signed_in = True
        st.rerun()
    if submitted:
        st.error("Wrong password.")
    st.stop()

# Imported after the gate, so a visitor without the password triggers no model calls.
from assistant import CaseInfo, find_article, read_email, save_case
from reflect import checked_draft
from tracing import log
from triage import triage

email = st.text_area("Customer email", height=150)

if st.button("Process email", disabled=not email.strip()):
    case, article, score, reply, why = None, None, None, "", None
    with st.spinner("Reading the email..."):
        try:
            route = triage(email)
            log("route", category=route.category)
            if route.category == "unclear":
                why = "unclear"
            else:
                case = read_email(email)
                if route.category == "billing":
                    why = "billing"
                else:
                    article, score = find_article(case.summary)
                    log("search_result", score=round(score, 3), matched=article.split(":")[0] if article else None)
                    if article:
                        reply = checked_draft(email, article)
                        if reply is None:
                            reply, why = "", "draft failed the check"
                    else:
                        why = "no help article"
        except Exception as error:
            log("processing_failed", error=type(error).__name__)
            article, why = None, "system error"
    if why:
        if case is None:
            case = CaseInfo(priority="Medium", product="Unknown", summary="Email not processed")
        case.summary = f"[Needs a person: {why}] {case.summary}"
    # Streamlit reruns this file on every click, so keep the result in session_state.
    st.session_state.pending = {"email": email, "case": case, "article": article, "score": score, "why": why}
    st.session_state.reply = reply
    st.session_state.pop("saved", None)


def save(approved: bool):
    # pop() removes the pending case, so a double click cannot create it twice.
    item = st.session_state.pop("pending", None)
    if item is None:
        return
    case_id = save_case(item["case"], item["email"], st.session_state.reply, approved)
    log("case_saved", case_id=case_id, priority=item["case"].priority, reply_approved=approved)
    st.session_state.saved = (case_id, approved)


if "pending" in st.session_state:
    item = st.session_state.pending
    case = item["case"]

    st.subheader("Case")
    st.write(f"**Priority:** {case.priority}")
    st.write(f"**Product:** {case.product}")
    st.write(f"**Summary:** {case.summary}")

    st.subheader("Help article")
    st.write(item["article"] or "None used.")
    if item["score"] is not None:
        st.caption(f"Match score: {item['score']:.3f}")

    if item["article"] and not item["why"]:
        st.subheader("Draft reply")
        st.text_area("You can edit it before approving", key="reply", height=250)
        approve, reject = st.columns(2)
        approve.button("Approve", type="primary", on_click=save, args=(True,))
        reject.button("Reject", on_click=save, args=(False,))
    else:
        st.warning(f"No reply drafted. A person needs to handle this one ({item['why']}).")
        st.button("Create case", on_click=save, args=(False,))

if "saved" in st.session_state:
    case_id, approved = st.session_state.saved
    note = "reply approved (sending is simulated)" if approved else "reply not sent"
    st.success(f"Created Salesforce case {case_id}, {note}.")