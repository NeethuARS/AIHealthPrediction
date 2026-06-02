import re
from datetime import date, datetime

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from email_validator import validate_email, EmailNotValidError

from ai_service import get_health_remark
from db import (
    init_db,
    create_patient,
    get_all_patients,
    get_patient_by_id,
    update_patient,
    delete_patient,
)

load_dotenv()

st.set_page_config(page_title="Health Prediction App", page_icon="🩺", layout="wide")

init_db()

st.title("🩺 Health Prediction Application")
st.caption("Create, update, view, and delete patient records. Remarks are generated using an external AI API.")

if "editing_id" not in st.session_state:
    st.session_state.editing_id = None

def parse_date_string(value):
    if not value:
        return None
    return datetime.strptime(value, "%Y-%m-%d").date()

def validate_inputs(full_name, dob_value, email, glucose, haemoglobin, cholesterol):
    errors = []

    if not full_name.strip():
        errors.append("Full Name is required.")

    if not isinstance(dob_value, date):
        errors.append("Date of Birth is required.")
    elif dob_value > date.today():
        errors.append("Date of Birth cannot be in the future.")

    try:
        validate_email(email)
    except EmailNotValidError:
        errors.append("Please enter a valid email address.")

    try:
        glucose = float(glucose)
    except ValueError:
        errors.append("Glucose must be numeric.")

    try:
        haemoglobin = float(haemoglobin)
    except ValueError:
        errors.append("Haemoglobin must be numeric.")

    try:
        cholesterol = float(cholesterol)
    except ValueError:
        errors.append("Cholesterol must be numeric.")

    return errors

patients = get_all_patients()

left, right = st.columns([1.05, 1.4])

with left:
    st.subheader("Patient Form")

    editing_patient = None
    if st.session_state.editing_id is not None:
        editing_patient = get_patient_by_id(st.session_state.editing_id)

    default_name = editing_patient["full_name"] if editing_patient else ""
    default_dob = parse_date_string(editing_patient["dob"]) if editing_patient else date(2000, 1, 1)
    default_email = editing_patient["email"] if editing_patient else ""
    default_glucose = str(editing_patient["glucose"]) if editing_patient else ""
    default_haemoglobin = str(editing_patient["haemoglobin"]) if editing_patient else ""
    default_cholesterol = str(editing_patient["cholesterol"]) if editing_patient else ""

    with st.form("patient_form", clear_on_submit=False):
        full_name = st.text_input("Full Name", value=default_name)
        dob_value = st.date_input("Date of Birth", value=default_dob, max_value=date.today())
        email = st.text_input("Email Address", value=default_email)
        glucose = st.text_input("Glucose", value=default_glucose)
        haemoglobin = st.text_input("Haemoglobin", value=default_haemoglobin)
        cholesterol = st.text_input("Cholesterol", value=default_cholesterol)

        submit_label = "Update Record" if editing_patient else "Save Record"
        submitted = st.form_submit_button(submit_label)

    if submitted:
        errors = validate_inputs(full_name, dob_value, email, glucose, haemoglobin, cholesterol)

        if errors:
            for error in errors:
                st.error(error)
        else:
            glucose_val = float(glucose)
            haemoglobin_val = float(haemoglobin)
            cholesterol_val = float(cholesterol)

            with st.spinner("Generating AI remark and saving record..."):
                try:
                    remarks = get_health_remark(glucose_val, haemoglobin_val, cholesterol_val)
                except Exception as e:
                    st.error(f"AI API error: {e}")
                    st.stop()

            if editing_patient:
                update_patient(
                    editing_patient["id"],
                    full_name.strip(),
                    dob_value.isoformat(),
                    email.strip(),
                    glucose_val,
                    haemoglobin_val,
                    cholesterol_val,
                    remarks,
                )
                st.success("Record updated successfully.")
                st.session_state.editing_id = None
            else:
                create_patient(
                    full_name.strip(),
                    dob_value.isoformat(),
                    email.strip(),
                    glucose_val,
                    haemoglobin_val,
                    cholesterol_val,
                    remarks,
                )
                st.success("Record saved successfully.")

            st.rerun()

    st.divider()

    if st.session_state.editing_id is not None:
        if st.button("Cancel Editing"):
            st.session_state.editing_id = None
            st.rerun()

with right:
    st.subheader("Stored Records")

    if patients:
        df = pd.DataFrame(patients)
        st.dataframe(
            df[["id", "full_name", "dob", "email", "glucose", "haemoglobin", "cholesterol", "remarks", "created_at"]],
            use_container_width=True,
            hide_index=True,
        )

        st.divider()

        options = {
            f'#{p["id"]} | {p["full_name"]} | {p["email"]}': p["id"]
            for p in patients
        }

        selected_label = st.selectbox("Select a record", list(options.keys()))
        selected_id = options[selected_label]

        c1, c2 = st.columns(2)

        with c1:
            if st.button("Load Selected Record for Editing"):
                st.session_state.editing_id = selected_id
                st.rerun()

        with c2:
            if st.button("Delete Selected Record"):
                delete_patient(selected_id)
                if st.session_state.editing_id == selected_id:
                    st.session_state.editing_id = None
                st.success("Record deleted successfully.")
                st.rerun()

    else:
        st.info("No records found yet.")