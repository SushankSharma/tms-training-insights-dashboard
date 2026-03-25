import pandas as pd
import json
import streamlit as st
from io import BytesIO
import plotly.express as px
from st_aggrid import AgGrid, GridOptionsBuilder

# Set page configuration
st.set_page_config(layout="wide", page_title="TMS Trng Insights Dashboard")


# Function to process multiple JSON files
@st.cache_data
def process_json():
    files = [
        "S_01-15_DEC24_response.JSON", "S_15-31_DEC24_response.JSON",
        "S_01-15_JAN25_response.JSON", "S_15-31_JAN25_response.JSON",
        "S_01-15_FEB25_response.JSON", "S_15-28_FEB25_response.JSON",
        "S_01-15_MAR25_response.JSON", "S_15-31_MAR25_response.JSON",
        "S_01-15_APR25_response.JSON", "S_15-30_APR25_response.JSON",
        "S_01-31_MAY25_response.JSON", "S_01-30_JUN25_response.JSON",
        "S_28MAY25_31JUL25_response.JSON", "S_01AUG25_30AUG25_response.JSON",
        "S_01SEPT25_30SEPT25_response.JSON", "S_01OCT25_31OCT25_response.JSON",
        "S_01NOV25_30NOV25_response.JSON", "S_01DEC25_31DEC25_response.JSON",
        "S_01JAN26_31JAN26_response.JSON"
    ]
    sessions, instructors, trainees = [], [], []

    for file in files:
        try:
            with open(file, "r") as uploaded_file:
                data = json.load(uploaded_file)
                for session in data["responseData"]:
                    for ses in session["sessions"]:
                        sessions.append({
                            "sessionId":
                            ses["sessionId"],
                            "date":
                            pd.to_datetime(ses["date"],
                                           format="%d/%m/%Y",
                                           errors="coerce"),
                            "trainingCourseCode [Curriculum]":
                            ses["trainingCourseCode"],
                            "componentName [Lesson]":
                            ses["componentName"],
                            "startTime":
                            ses["startTime"],
                            "endTime":
                            ses["endTime"]
                        })
                        for instr in ses["instructors"]:
                            instructors.append({
                                "sessionId":
                                ses["sessionId"],
                                "instructor":
                                f"{instr['name']} ({instr['staffNumber']})",
                                "email_instructor":
                                instr.get("email", "N/A"),
                                "dutyCode_instructor":
                                instr["dutyCode"]
                            })
                        for trainee in ses["trainee"]:
                            trainees.append({
                                "sessionId":
                                ses["sessionId"],
                                "trainee":
                                f"{trainee['name']} ({trainee['staffNumber']})",
                                "email_trainee":
                                trainee.get("email", "N/A"),
                                "dutyCode_trainee":
                                trainee["dutyCode"]
                            })
        except FileNotFoundError:
            st.error(f"File {file} not found.")
            return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

    return pd.DataFrame(sessions), pd.DataFrame(instructors), pd.DataFrame(
        trainees)


# Process JSON data
sessions_df, instructors_df, trainees_df = process_json()

# Merge DataFrames
merged_df = sessions_df.merge(instructors_df, on="sessionId",
                              how="left").merge(trainees_df,
                                                on="sessionId",
                                                how="left")
merged_df = merged_df.sort_values(by="date", ascending=False)

# Top-Level KPIs
st.markdown(
    "<h1 style='text-align: center;'>GRD/SIM Training Insight DB / Dec 2024 - Jan 2026</h1>",
    unsafe_allow_html=True)

# CSS for enhanced styling
st.markdown("""
    <style>
        .flex-container {
            display: flex;
            gap: 20px;
            margin-bottom: 20px;
            align-items: center;
        }
        .filter-item {
            flex: 1;
            min-width: 200px;
        }
        .kpi-box {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            border: 1px solid #ccc;
            border-radius: 10px;
            padding: 10px;
            margin: 5px;
            font-size: 14px;
        }
        .kpi-header {
            font-weight: bold;
            font-size: 16px;
        }
    </style>
    """,
            unsafe_allow_html=True)

# Calculate KPI Metrics
total_curriculums = sessions_df["trainingCourseCode [Curriculum]"].nunique()
total_lessons = sessions_df["componentName [Lesson]"].nunique()
total_trainers = instructors_df["instructor"].nunique()
total_trainees = trainees_df["trainee"].nunique()
top_trainer = instructors_df["instructor"].value_counts().idxmax()
top_trainer_sessions = instructors_df["instructor"].value_counts().max()
top_trainee = trainees_df["trainee"].value_counts().idxmax()
top_trainee_sessions = trainees_df["trainee"].value_counts().max()

# Display KPIs
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(
        f"<div class='kpi-box'><div class='kpi-header'>Total Curriculums</div>{total_curriculums}</div>",
        unsafe_allow_html=True)
    st.markdown(
        f"<div class='kpi-box'><div class='kpi-header'>Top Trainer</div>{top_trainer}</div>",
        unsafe_allow_html=True)
with col2:
    st.markdown(
        f"<div class='kpi-box'><div class='kpi-header'>Total Lessons</div>{total_lessons}</div>",
        unsafe_allow_html=True)
    st.markdown(
        f"<div class='kpi-box'><div class='kpi-header'>Top Trainer Sessions</div>{top_trainer_sessions}</div>",
        unsafe_allow_html=True)
with col3:
    st.markdown(
        f"<div class='kpi-box'><div class='kpi-header'>Total Trainers</div>{total_trainers}</div>",
        unsafe_allow_html=True)
    st.markdown(
        f"<div class='kpi-box'><div class='kpi-header'>Top Trainee</div>{top_trainee}</div>",
        unsafe_allow_html=True)
with col4:
    st.markdown(
        f"<div class='kpi-box'><div class='kpi-header'>Total Trainees</div>{total_trainees}</div>",
        unsafe_allow_html=True)
    st.markdown(
        f"<div class='kpi-box'><div class='kpi-header'>Top Trainee Sessions</div>{top_trainee_sessions}</div>",
        unsafe_allow_html=True)

# Filtered by Trainee Duty Codes
st.header("Filtered by Trainee Duty Codes")
selected_duty_codes = st.multiselect(
    "Select Trainee Duty Codes",
    merged_df["dutyCode_trainee"].dropna().unique(),
    help="Filter results based on trainee duty codes.")

if selected_duty_codes:
    duty_filtered_df = merged_df[merged_df["dutyCode_trainee"].isin(
        selected_duty_codes)]

    st.markdown("<div class='flex-container'>", unsafe_allow_html=True)
    start_date = st.date_input("Start Date",
                               value=duty_filtered_df["date"].min())
    end_date = st.date_input("End Date", value=duty_filtered_df["date"].max())
    search_text = st.text_input("Search",
                                placeholder="Search across all columns...")
    st.markdown("</div>", unsafe_allow_html=True)

    # Apply filters
    duty_filtered_df = duty_filtered_df[
        (duty_filtered_df["date"] >= pd.Timestamp(start_date))
        & (duty_filtered_df["date"] <= pd.Timestamp(end_date))]
    if search_text:
        duty_filtered_df = duty_filtered_df[duty_filtered_df.apply(
            lambda row: row.astype(str).str.contains(search_text, case=False
                                                     ).any(),
            axis=1)]

    st.subheader("Filtered Results by Duty Codes")
    display_columns = [
        col for col in duty_filtered_df.columns if col != "sessionId"
    ]
    gb = GridOptionsBuilder.from_dataframe(duty_filtered_df[display_columns])
    gb.configure_default_column(sortable=True, filterable=True, resizable=True)
    AgGrid(duty_filtered_df[display_columns],
           gridOptions=gb.build(),
           height=300,
           theme="streamlit")

    st.subheader("Lesson Distribution by Duty Codes")
    insights_chart = duty_filtered_df.groupby(
        ["trainingCourseCode [Curriculum]",
         "componentName [Lesson]"]).size().reset_index(name="Count")
    col_bar, col_pie = st.columns(2)
    with col_bar:
        fig = px.bar(insights_chart,
                     x="trainingCourseCode [Curriculum]",
                     y="Count",
                     color="componentName [Lesson]",
                     title="Lesson Distribution (Bar)")
        st.plotly_chart(fig, use_container_width=True)
    with col_pie:
        pie_fig = px.pie(insights_chart,
                         names="componentName [Lesson]",
                         values="Count",
                         title="Lesson Distribution (Pie)")
        st.plotly_chart(pie_fig, use_container_width=True)

    st.subheader("Download Filtered Data")
    duty_display_columns = [
        col for col in duty_filtered_df.columns if col != "sessionId"
    ]
    duty_buffer = BytesIO()
    with pd.ExcelWriter(duty_buffer, engine="xlsxwriter") as writer:
        duty_filtered_df[duty_display_columns].to_excel(writer,
                                                        index=False,
                                                        sheet_name="Duty Code Filter")
    csv_data = duty_filtered_df[duty_display_columns].to_csv(index=False).encode("utf-8")
    dl_col1, dl_col2 = st.columns(2)
    with dl_col1:
        st.download_button(
            label="Download as Excel",
            data=duty_buffer.getvalue(),
            file_name="duty_code_filtered_results.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="duty_excel_download")
    with dl_col2:
        st.download_button(
            label="Download as CSV",
            data=csv_data,
            file_name="duty_code_filtered_results.csv",
            mime="text/csv",
            key="duty_csv_download")

# Filtered by Instructor
st.header("Filtered by Instructor")
selected_instructors = st.multiselect(
    "Select Instructor(s)",
    sorted(merged_df["instructor"].dropna().unique()),
    help="Filter results based on selected instructors.")

if selected_instructors:
    instr_filtered_df = merged_df[merged_df["instructor"].isin(
        selected_instructors)]

    st.markdown("<div class='flex-container'>", unsafe_allow_html=True)
    instr_start_date = st.date_input("Start Date",
                                     value=instr_filtered_df["date"].min(),
                                     key="instr_start_date")
    instr_end_date = st.date_input("End Date",
                                   value=instr_filtered_df["date"].max(),
                                   key="instr_end_date")
    instr_search_text = st.text_input("Search",
                                      placeholder="Search across all columns...",
                                      key="instr_search_text")
    st.markdown("</div>", unsafe_allow_html=True)

    instr_filtered_df = instr_filtered_df[
        (instr_filtered_df["date"] >= pd.Timestamp(instr_start_date))
        & (instr_filtered_df["date"] <= pd.Timestamp(instr_end_date))]
    if instr_search_text:
        instr_filtered_df = instr_filtered_df[instr_filtered_df.apply(
            lambda row: row.astype(str).str.contains(instr_search_text,
                                                     case=False).any(),
            axis=1)]

    st.subheader("Filtered Results by Instructor")
    instr_display_columns = [
        col for col in instr_filtered_df.columns if col != "sessionId"
    ]
    gb = GridOptionsBuilder.from_dataframe(instr_filtered_df[instr_display_columns])
    gb.configure_default_column(sortable=True, filterable=True, resizable=True)
    AgGrid(instr_filtered_df[instr_display_columns],
           gridOptions=gb.build(),
           height=300,
           theme="streamlit")

    st.subheader("Sessions by Curriculum for Selected Instructor(s)")
    instr_chart = instr_filtered_df.groupby(
        ["trainingCourseCode [Curriculum]",
         "componentName [Lesson]"]).size().reset_index(name="Count")
    col_bar2, col_pie2 = st.columns(2)
    with col_bar2:
        instr_bar = px.bar(instr_chart,
                           x="trainingCourseCode [Curriculum]",
                           y="Count",
                           color="componentName [Lesson]",
                           title="Lesson Distribution by Instructor (Bar)")
        st.plotly_chart(instr_bar, use_container_width=True)
    with col_pie2:
        instr_pie = px.pie(instr_chart,
                           names="componentName [Lesson]",
                           values="Count",
                           title="Lesson Distribution by Instructor (Pie)")
        st.plotly_chart(instr_pie, use_container_width=True)

    st.subheader("Download Filtered Data")
    instr_buffer = BytesIO()
    with pd.ExcelWriter(instr_buffer, engine="xlsxwriter") as writer:
        instr_filtered_df[instr_display_columns].to_excel(writer,
                                                          index=False,
                                                          sheet_name="Instructor Filter")
    instr_csv = instr_filtered_df[instr_display_columns].to_csv(index=False).encode("utf-8")
    dl_col3, dl_col4 = st.columns(2)
    with dl_col3:
        st.download_button(
            label="Download as Excel",
            data=instr_buffer.getvalue(),
            file_name="instructor_filtered_results.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="instr_excel_download")
    with dl_col4:
        st.download_button(
            label="Download as CSV",
            data=instr_csv,
            file_name="instructor_filtered_results.csv",
            mime="text/csv",
            key="instr_csv_download")

# Filtered by Trainee
st.header("Filtered by Trainee")
selected_trainees = st.multiselect(
    "Select Trainee(s)",
    sorted(merged_df["trainee"].dropna().unique()),
    help="Filter results based on selected trainees.")

if selected_trainees:
    trainee_filtered_df = merged_df[merged_df["trainee"].isin(
        selected_trainees)]

    st.markdown("<div class='flex-container'>", unsafe_allow_html=True)
    trainee_start_date = st.date_input("Start Date",
                                       value=trainee_filtered_df["date"].min(),
                                       key="trainee_start_date")
    trainee_end_date = st.date_input("End Date",
                                     value=trainee_filtered_df["date"].max(),
                                     key="trainee_end_date")
    trainee_search_text = st.text_input("Search",
                                        placeholder="Search across all columns...",
                                        key="trainee_search_text")
    st.markdown("</div>", unsafe_allow_html=True)

    trainee_filtered_df = trainee_filtered_df[
        (trainee_filtered_df["date"] >= pd.Timestamp(trainee_start_date))
        & (trainee_filtered_df["date"] <= pd.Timestamp(trainee_end_date))]
    if trainee_search_text:
        trainee_filtered_df = trainee_filtered_df[trainee_filtered_df.apply(
            lambda row: row.astype(str).str.contains(trainee_search_text,
                                                     case=False).any(),
            axis=1)]

    st.subheader("Filtered Results by Trainee")
    trainee_display_columns = [
        col for col in trainee_filtered_df.columns if col != "sessionId"
    ]
    gb = GridOptionsBuilder.from_dataframe(trainee_filtered_df[trainee_display_columns])
    gb.configure_default_column(sortable=True, filterable=True, resizable=True)
    AgGrid(trainee_filtered_df[trainee_display_columns],
           gridOptions=gb.build(),
           height=300,
           theme="streamlit")

    st.subheader("Sessions by Curriculum for Selected Trainee(s)")
    trainee_chart = trainee_filtered_df.groupby(
        ["trainingCourseCode [Curriculum]",
         "componentName [Lesson]"]).size().reset_index(name="Count")
    col_bar3, col_pie3 = st.columns(2)
    with col_bar3:
        trainee_bar = px.bar(trainee_chart,
                             x="trainingCourseCode [Curriculum]",
                             y="Count",
                             color="componentName [Lesson]",
                             title="Lesson Distribution by Trainee (Bar)")
        st.plotly_chart(trainee_bar, use_container_width=True)
    with col_pie3:
        trainee_pie = px.pie(trainee_chart,
                             names="componentName [Lesson]",
                             values="Count",
                             title="Lesson Distribution by Trainee (Pie)")
        st.plotly_chart(trainee_pie, use_container_width=True)

    st.subheader("Download Filtered Data")
    trainee_buffer = BytesIO()
    with pd.ExcelWriter(trainee_buffer, engine="xlsxwriter") as writer:
        trainee_filtered_df[trainee_display_columns].to_excel(writer,
                                                              index=False,
                                                              sheet_name="Trainee Filter")
    trainee_csv = trainee_filtered_df[trainee_display_columns].to_csv(index=False).encode("utf-8")
    dl_col5, dl_col6 = st.columns(2)
    with dl_col5:
        st.download_button(
            label="Download as Excel",
            data=trainee_buffer.getvalue(),
            file_name="trainee_filtered_results.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="trainee_excel_download")
    with dl_col6:
        st.download_button(
            label="Download as CSV",
            data=trainee_csv,
            file_name="trainee_filtered_results.csv",
            mime="text/csv",
            key="trainee_csv_download")

# Curriculum and Lesson Insights
st.header("Curriculum and Lesson Insights")
selected_courses = st.multiselect(
    "Select Curriculums (Training Course Codes)",
    merged_df["trainingCourseCode [Curriculum]"].dropna().unique(),
    help="Choose a curriculum to view its lessons.")

if selected_courses:
    filtered_df = merged_df[merged_df["trainingCourseCode [Curriculum]"].isin(
        selected_courses)]
    lessons = filtered_df["componentName [Lesson]"].dropna().unique().tolist()
    select_all = st.checkbox("Select All Lessons", value=False)
    selected_components = lessons if select_all else st.multiselect(
        "Select Lessons (Component Names)", lessons)

    if selected_components:
        final_filtered_df = filtered_df[
            filtered_df["componentName [Lesson]"].isin(selected_components)]

        st.markdown("<div class='flex-container'>", unsafe_allow_html=True)
        start_date = st.date_input("Start Date",
                                   value=final_filtered_df["date"].min(),
                                   key="lesson_start_date")
        end_date = st.date_input("End Date",
                                 value=final_filtered_df["date"].max(),
                                 key="lesson_end_date")
        search_text = st.text_input("Search",
                                    placeholder="Search across all columns...",
                                    key="lesson_search_text")
        st.markdown("</div>", unsafe_allow_html=True)

        # Apply filters
        final_filtered_df = final_filtered_df[
            (final_filtered_df["date"] >= pd.Timestamp(start_date))
            & (final_filtered_df["date"] <= pd.Timestamp(end_date))]
        if search_text:
            final_filtered_df = final_filtered_df[final_filtered_df.apply(
                lambda row: row.astype(str).str.contains(search_text,
                                                         case=False).any(),
                axis=1)]

        st.subheader("Filtered Results by Curriculum and Lesson")
        display_columns = [
            col for col in final_filtered_df.columns if col != "sessionId"
        ]
        gb = GridOptionsBuilder.from_dataframe(
            final_filtered_df[display_columns])
        gb.configure_default_column(sortable=True,
                                    filterable=True,
                                    resizable=True)
        AgGrid(final_filtered_df[display_columns],
               gridOptions=gb.build(),
               height=300,
               theme="streamlit")

        # Visualization
        st.subheader("Lesson Distribution by Curriculum Names")
        distribution_chart = final_filtered_df.groupby(
            ["trainingCourseCode [Curriculum]",
             "componentName [Lesson]"]).size().reset_index(name="Count")
        col_tree, col_pie4 = st.columns(2)
        with col_tree:
            distribution_fig = px.treemap(
                distribution_chart,
                path=["trainingCourseCode [Curriculum]", "componentName [Lesson]"],
                values="Count",
                title="Lesson Distribution by Curriculum (Treemap)")
            st.plotly_chart(distribution_fig, use_container_width=True)
        with col_pie4:
            curriculum_pie = px.pie(distribution_chart,
                                    names="componentName [Lesson]",
                                    values="Count",
                                    title="Lesson Distribution by Curriculum (Pie)")
            st.plotly_chart(curriculum_pie, use_container_width=True)

        # Download filtered data
        st.subheader("Download Filtered Data")
        buffer = BytesIO()
        with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
            final_filtered_df.to_excel(writer,
                                       index=False,
                                       sheet_name="Filtered Data")
        csv_export = final_filtered_df.to_csv(index=False).encode("utf-8")
        dl_col7, dl_col8 = st.columns(2)
        with dl_col7:
            st.download_button(
                label="Download as Excel",
                data=buffer.getvalue(),
                file_name="filtered_results.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="curriculum_excel_download")
        with dl_col8:
            st.download_button(
                label="Download as CSV",
                data=csv_export,
                file_name="filtered_results.csv",
                mime="text/csv",
                key="curriculum_csv_download")
