import streamlit as st
import pandas as pd
from database import (
    create_tables,
    seed_data,
    upgrade_volunteers_table,
    get_table,
    get_columns,
    insert_record,
    update_record,
    get_record_by_id
)

create_tables()
seed_data()
upgrade_volunteers_table()

st.set_page_config(
    page_title="AHV Office System",
    layout="wide"
)

st.title("African Hidden Voices (AHV)")
st.subheader("AHV Office System Version 4")

menu = st.sidebar.radio(
    "AHV Office Menu",
    [
        "Dashboard",
        "Executive Members",
        "Departments",
        "Provincial Groups",
        "Projects",
        "Tasks",
        "Volunteers",
        "Meetings",
        "IYK Approvals",
        "Collaborations",
        "Publications",
	"Archive Centre",
	"Performance Reviews",
	"Office Control",
	"Reports"
    ]
)


def show_table(title, table_name):
    st.header(title)
    rows = get_table(table_name)
    columns = get_columns(table_name)

    if rows:
        df = pd.DataFrame(rows, columns=columns)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No records captured yet.")


if menu == "Dashboard":
    st.header("AHV Executive Office Dashboard")
    st.caption("Central operational view of AHV institutional activity, approvals, projects, tasks and office priorities.")

    executive_members = get_table("executive_members")
    departments = get_table("departments")
    provincial_groups = get_table("provincial_groups")
    projects = get_table("projects")
    tasks = get_table("tasks")
    volunteers = get_table("volunteers")
    meetings = get_table("meetings")
    approvals = get_table("approvals")
    collaborations = get_table("collaborations")
    publications = get_table("publications")

    df_departments = pd.DataFrame(departments, columns=get_columns("departments")) if departments else pd.DataFrame()
    df_projects = pd.DataFrame(projects, columns=get_columns("projects")) if projects else pd.DataFrame()
    df_tasks = pd.DataFrame(tasks, columns=get_columns("tasks")) if tasks else pd.DataFrame()
    df_approvals = pd.DataFrame(approvals, columns=get_columns("approvals")) if approvals else pd.DataFrame()
    df_meetings = pd.DataFrame(meetings, columns=get_columns("meetings")) if meetings else pd.DataFrame()
    df_collaborations = pd.DataFrame(collaborations, columns=get_columns("collaborations")) if collaborations else pd.DataFrame()
    df_publications = pd.DataFrame(publications, columns=get_columns("publications")) if publications else pd.DataFrame()

    active_departments = len(df_departments[df_departments["status"] == "Active"]) if not df_departments.empty else 0
    pending_departments = len(df_departments[df_departments["approval_status"] == "Pending IYK Approval"]) if not df_departments.empty else 0
    active_projects = len(df_projects[df_projects["status"] == "In Progress"]) if not df_projects.empty else 0
    urgent_tasks = len(df_tasks[df_tasks["priority"] == "Urgent"]) if not df_tasks.empty else 0
    pending_approvals = len(df_approvals[df_approvals["status"] == "Pending"]) if not df_approvals.empty else 0
    publications_in_progress = len(df_publications[df_publications["status"].isin(["Drafting", "Review", "Pending IYK Approval"])]) if not df_publications.empty else 0

    st.subheader("Institutional Snapshot")

    col1, col2, col3 = st.columns(3)
    col1.metric("Executive Members", len(executive_members))
    col2.metric("Active Departments", active_departments)
    col3.metric("Pending Departments", pending_departments)

    col4, col5, col6 = st.columns(3)
    col4.metric("Projects In Progress", active_projects)
    col5.metric("Urgent Tasks", urgent_tasks)
    col6.metric("Pending IYK Approvals", pending_approvals)

    col7, col8, col9 = st.columns(3)
    col7.metric("Volunteers", len(volunteers))
    col8.metric("Collaborations", len(collaborations))
    col9.metric("Publications In Progress", publications_in_progress)

    st.markdown("---")

    st.subheader("Office Priority Alerts")

    alert_col1, alert_col2 = st.columns(2)

    with alert_col1:
        st.markdown("### Pending IYK Approvals")
        if not df_approvals.empty:
            pending = df_approvals[df_approvals["status"] == "Pending"]
            if not pending.empty:
                st.dataframe(pending[["item_title", "category", "submitted_by", "submitted_date", "status"]], use_container_width=True)
            else:
                st.success("No pending IYK approvals.")
        else:
            st.info("No approval items captured yet.")

    with alert_col2:
        st.markdown("### Urgent Tasks")
        if not df_tasks.empty:
            urgent = df_tasks[df_tasks["priority"] == "Urgent"]
            if not urgent.empty:
                st.dataframe(urgent[["task_title", "linked_project", "assigned_to", "status", "due_date"]], use_container_width=True)
            else:
                st.success("No urgent tasks.")
        else:
            st.info("No tasks captured yet.")

    st.markdown("---")

    st.subheader("Operational Activity")

    tab1, tab2, tab3, tab4 = st.tabs([
        "Projects",
        "Departments",
        "Publications",
        "Recent Meetings"
    ])

    with tab1:
        if not df_projects.empty:
            st.dataframe(df_projects[["title", "department", "project_owner", "status", "priority", "deadline"]], use_container_width=True)
        else:
            st.info("No projects captured yet.")

    with tab2:
        if not df_departments.empty:
            st.dataframe(df_departments[["name", "status", "approval_status", "department_head"]], use_container_width=True)
        else:
            st.info("No departments captured yet.")

    with tab3:
        if not df_publications.empty:
            st.dataframe(df_publications[["title", "publication_type", "lead_author", "status", "requires_iyk_approval"]], use_container_width=True)
        else:
            st.info("No publications captured yet.")

    with tab4:
        if not df_meetings.empty:
            st.dataframe(df_meetings[["title", "meeting_date", "meeting_type", "responsible_person"]], use_container_width=True)
        else:
            st.info("No meetings captured yet.")


elif menu == "Executive Members":
    show_table("AHV Executive Members", "executive_members")


elif menu == "Departments":
    show_table("AHV Departments", "departments")

    st.markdown("---")
    st.subheader("Add Department")

    with st.form("add_department"):
        name = st.text_input("Department Name")
        status = st.selectbox("Status", ["Active", "Pending", "Inactive"])
        approval_status = st.selectbox("Approval Status", ["Approved", "Pending IYK Approval", "Not Submitted"])
        department_head = st.text_input("Department Head")
        notes = st.text_area("Notes")

        submitted = st.form_submit_button("Save Department")

        if submitted:
            insert_record("departments", {
                "name": name,
                "status": status,
                "approval_status": approval_status,
                "department_head": department_head,
                "notes": notes
            })
            st.success("Department saved successfully.")
            st.rerun()


elif menu == "Provincial Groups":
    show_table("Provincial Groups", "provincial_groups")

    st.markdown("---")
    st.subheader("Add Provincial Group")

    with st.form("add_province"):
        province = st.text_input("Province")
        coordinator = st.text_input("Coordinator")
        status = st.selectbox("Status", ["Active", "Pending", "Inactive"])
        notes = st.text_area("Notes")

        submitted = st.form_submit_button("Save Provincial Group")

        if submitted:
            insert_record("provincial_groups", {
                "province": province,
                "coordinator": coordinator,
                "status": status,
                "notes": notes
            })
            st.success("Provincial group saved successfully.")
            st.rerun()


elif menu == "Projects":
    show_table("Projects", "projects")

    st.markdown("---")
    st.subheader("Add Project")

    with st.form("add_project"):
        title = st.text_input("Project Title")
        department = st.text_input("Department")
        project_owner = st.text_input("Project Owner")
        status = st.selectbox("Status", ["Not Started", "In Progress", "Pending Review", "Completed", "On Hold"])
        priority = st.selectbox("Priority", ["Low", "Medium", "High", "Urgent"])
        start_date = st.date_input("Start Date")
        deadline = st.date_input("Deadline")
        requires_iyk_approval = st.selectbox("Requires IYK Approval?", ["No", "Yes"])
        notes = st.text_area("Notes")

        submitted = st.form_submit_button("Save Project")

        if submitted:
            insert_record("projects", {
                "title": title,
                "department": department,
                "project_owner": project_owner,
                "status": status,
                "priority": priority,
                "start_date": str(start_date),
                "deadline": str(deadline),
                "requires_iyk_approval": requires_iyk_approval,
                "notes": notes
            })
            st.success("Project saved successfully.")
            st.rerun()


elif menu == "Tasks":
    show_table("Tasks", "tasks")

    st.markdown("---")
    st.subheader("Add Task")

    with st.form("add_task"):
        task_title = st.text_input("Task Title")
        linked_project = st.text_input("Linked Project")
        assigned_to = st.text_input("Assigned To")
        department = st.text_input("Department")
        priority = st.selectbox("Priority", ["Low", "Medium", "High", "Urgent"])
        status = st.selectbox("Status", ["Not Started", "In Progress", "Pending Review", "Completed", "On Hold"])
        due_date = st.date_input("Due Date")
        requires_iyk_approval = st.selectbox("Requires IYK Approval?", ["No", "Yes"])
        notes = st.text_area("Notes")

        submitted = st.form_submit_button("Save Task")

        if submitted:
            insert_record("tasks", {
                "task_title": task_title,
                "linked_project": linked_project,
                "assigned_to": assigned_to,
                "department": department,
                "priority": priority,
                "status": status,
                "due_date": str(due_date),
                "requires_iyk_approval": requires_iyk_approval,
                "notes": notes
            })
            st.success("Task saved successfully.")
            st.rerun()


elif menu == "Volunteers":
    st.header("People & Volunteers Register")
    st.caption("Volunteer profiles, provincial groups, departments, paperwork and IYK review support.")

    rows = get_table("volunteers")
    columns = get_columns("volunteers")

    df_volunteers = pd.DataFrame(rows, columns=columns) if rows else pd.DataFrame()

    if not df_volunteers.empty:
        total_volunteers = len(df_volunteers)
        paperwork_complete = len(df_volunteers[df_volunteers["paperwork_status"] == "Complete"])
        pending_paperwork = len(df_volunteers[df_volunteers["paperwork_status"] != "Complete"])
        pending_iyk_review = len(df_volunteers[df_volunteers["iyk_review_status"] == "Pending IYK Review"])

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Volunteers", total_volunteers)
        col2.metric("Paperwork Complete", paperwork_complete)
        col3.metric("Pending Paperwork", pending_paperwork)
        col4.metric("Pending IYK Review", pending_iyk_review)

        st.markdown("---")

        st.subheader("Volunteer Chart by Province")

        if "province" in df_volunteers.columns:
            province_chart = df_volunteers["province"].value_counts().reset_index()
            province_chart.columns = ["Province", "Volunteers"]
            st.bar_chart(province_chart.set_index("Province"))

        st.subheader("Volunteer Chart by Department")

        if "department" in df_volunteers.columns:
            department_chart = df_volunteers["department"].value_counts().reset_index()
            department_chart.columns = ["Department", "Volunteers"]
            st.bar_chart(department_chart.set_index("Department"))

        st.markdown("---")
        st.subheader("Volunteer Profile Cards")

        for _, row in df_volunteers.iterrows():
            with st.expander(f"{row['full_name']} | {row['province']} | {row['department']}"):
                colA, colB = st.columns([1, 2])

                with colA:
                    if row.get("profile_photo_path"):
                        st.image(row["profile_photo_path"], caption=row["full_name"], use_container_width=True)
                    else:
                        st.info("No profile photo uploaded.")

                    if row.get("video_bio_path"):
                        st.video(row["video_bio_path"])
                    else:
                        st.info("No video bio uploaded.")

                with colB:
                    st.write(f"**Role:** {row.get('role', '')}")
                    st.write(f"**Phone:** {row.get('phone', '')}")
                    st.write(f"**Email:** {row.get('email', '')}")
                    st.write(f"**Status:** {row.get('status', '')}")
                    st.write(f"**Paperwork Status:** {row.get('paperwork_status', '')}")
                    st.write(f"**IYK Review Status:** {row.get('iyk_review_status', '')}")

                    st.markdown("### Paperwork Checklist")
                    st.write(f"**NDA Signed:** {row.get('nda_signed', '')}")
                    st.write(f"**Volunteer Form Signed:** {row.get('volunteer_form_signed', '')}")
                    st.write(f"**IP Agreement Signed:** {row.get('ip_agreement_signed', '')}")
                    st.write(f"**POPIA Consent Signed:** {row.get('popia_consent_signed', '')}")
                    st.write(f"**ID Copy Received:** {row.get('id_copy_received', '')}")

                    st.markdown("### Notes")
                    st.write(row.get("notes", ""))

        st.markdown("---")
        st.subheader("Full Volunteer Register")
        st.dataframe(df_volunteers, use_container_width=True)

    else:
        st.info("No volunteers captured yet.")

    st.markdown("---")
    st.subheader("Add Volunteer Profile")

    with st.form("add_volunteer_profile"):
        full_name = st.text_input("Full Name")
        province = st.text_input("Province")
        department = st.text_input("Department")
        role = st.text_input("Role")
        phone = st.text_input("Phone")
        email = st.text_input("Email")

        profile_photo = st.file_uploader("Upload Profile Photo", type=["jpg", "jpeg", "png"])
        video_bio = st.file_uploader("Upload Short Video Bio", type=["mp4", "mov", "avi"])

        paperwork_status = st.selectbox("Paperwork Status", ["Pending", "Incomplete", "Complete"])
        nda_signed = st.selectbox("NDA Signed?", ["No", "Yes"])
        volunteer_form_signed = st.selectbox("Volunteer Form Signed?", ["No", "Yes"])
        ip_agreement_signed = st.selectbox("IP Agreement Signed?", ["No", "Yes"])
        popia_consent_signed = st.selectbox("POPIA Consent Signed?", ["No", "Yes"])
        id_copy_received = st.selectbox("ID Copy Received?", ["No", "Yes"])
        iyk_review_status = st.selectbox("IYK Review Status", ["Not Submitted", "Pending IYK Review", "Reviewed"])
        status = st.selectbox("Volunteer Status", ["Active", "Pending", "Inactive", "Removed"])
        notes = st.text_area("Notes")

        submitted = st.form_submit_button("Save Volunteer Profile")

        if submitted:
            photo_path = save_uploaded_file(profile_photo, "photos")
            video_path = save_uploaded_file(video_bio, "videos")

            insert_record("volunteers", {
                "full_name": full_name,
                "province": province,
                "department": department,
                "role": role,
                "phone": phone,
                "email": email,
                "profile_photo_path": photo_path,
                "video_bio_path": video_path,
                "paperwork_status": paperwork_status,
                "nda_signed": nda_signed,
                "volunteer_form_signed": volunteer_form_signed,
                "ip_agreement_signed": ip_agreement_signed,
                "popia_consent_signed": popia_consent_signed,
                "id_copy_received": id_copy_received,
                "iyk_review_status": iyk_review_status,
                "status": status,
                "notes": notes
            })

            st.success("Volunteer profile saved successfully.")
            st.rerun()


elif menu == "Meetings":
    show_table("Meetings", "meetings")

    st.markdown("---")
    st.subheader("Add Meeting")

    with st.form("add_meeting"):
        title = st.text_input("Meeting Title")
        meeting_date = st.date_input("Meeting Date")
        meeting_type = st.selectbox("Meeting Type", ["Executive", "Departmental", "Provincial", "Project", "External"])
        attendees = st.text_area("Attendees")
        decisions = st.text_area("Decisions")
        action_items = st.text_area("Action Items")
        responsible_person = st.text_input("Responsible Person")
        notes = st.text_area("Notes")

        submitted = st.form_submit_button("Save Meeting")

        if submitted:
            insert_record("meetings", {
                "title": title,
                "meeting_date": str(meeting_date),
                "meeting_type": meeting_type,
                "attendees": attendees,
                "decisions": decisions,
                "action_items": action_items,
                "responsible_person": responsible_person,
                "notes": notes
            })
            st.success("Meeting saved successfully.")
            st.rerun()


elif menu == "IYK Approvals":
    show_table("IYK Approval Tracker", "approvals")

    st.markdown("---")
    st.subheader("Add Approval Item")

    with st.form("add_approval"):
        item_title = st.text_input("Item Title")
        category = st.selectbox("Category", ["Project", "Task", "Collaboration", "Publication", "Department", "Other"])
        submitted_by = st.text_input("Submitted By")
        submitted_date = st.date_input("Submitted Date")
        status = st.selectbox("Status", ["Pending", "Approved", "Rejected", "Needs Revision"])
        decision_date = st.text_input("Decision Date / Notes")
        notes = st.text_area("Notes")

        submitted = st.form_submit_button("Save Approval Item")

        if submitted:
            insert_record("approvals", {
                "item_title": item_title,
                "category": category,
                "submitted_by": submitted_by,
                "submitted_date": str(submitted_date),
                "status": status,
                "decision_date": decision_date,
                "notes": notes
            })
            st.success("Approval item saved successfully.")
            st.rerun()


elif menu == "Collaborations":
    show_table("Collaborations", "collaborations")

    st.markdown("---")
    st.subheader("Add Collaboration")

    with st.form("add_collaboration"):
        institution_name = st.text_input("Institution Name")
        contact_person = st.text_input("Contact Person")
        collaboration_type = st.text_input("Collaboration Type")
        status = st.selectbox("Status", ["Exploratory", "Pending IYK Approval", "Approved", "Active", "On Hold", "Ended"])
        requires_iyk_approval = st.selectbox("Requires IYK Approval?", ["Yes", "No"])
        notes = st.text_area("Notes")

        submitted = st.form_submit_button("Save Collaboration")

        if submitted:
            insert_record("collaborations", {
                "institution_name": institution_name,
                "contact_person": contact_person,
                "collaboration_type": collaboration_type,
                "status": status,
                "requires_iyk_approval": requires_iyk_approval,
                "notes": notes
            })
            st.success("Collaboration saved successfully.")
            st.rerun()


elif menu == "Publications":
    show_table("Publications", "publications")

    st.markdown("---")
    st.subheader("Add Publication")

    with st.form("add_publication"):
        title = st.text_input("Publication Title")
        publication_type = st.selectbox("Publication Type", ["Book", "Article", "Report", "Paper", "Podcast", "Documentary", "Other"])
        lead_author = st.text_input("Lead Author")
        department = st.text_input("Department")
        status = st.selectbox("Status", ["Idea", "Drafting", "Review", "Pending IYK Approval", "Approved", "Published"])
        requires_iyk_approval = st.selectbox("Requires IYK Approval?", ["Yes", "No"])
        notes = st.text_area("Notes")

        submitted = st.form_submit_button("Save Publication")

        if submitted:
            insert_record("publications", {
                "title": title,
                "publication_type": publication_type,
                "lead_author": lead_author,
                "department": department,
                "status": status,
                "requires_iyk_approval": requires_iyk_approval,
                "notes": notes
            })
            st.success("Publication saved successfully.")
            st.rerun()

elif menu == "Performance Reviews":
    st.header("Performance Reviews")
    st.caption("Performance monitoring for volunteers, researchers, department heads and AHV executive researchers, excluding the Chairman and President.")

    rows = get_table("performance_reviews")
    columns = get_columns("performance_reviews")
    df_reviews = pd.DataFrame(rows, columns=columns) if rows else pd.DataFrame()

    st.subheader("Add Performance Review")

    with st.form("add_performance_review"):
        person_name = st.text_input("Full Name")
        person_category = st.selectbox(
            "Person Category",
            ["Volunteer", "Researcher", "Senior Researcher", "Department Head", "Chairperson", "Deputy Chairperson"]
        )
        position_or_role = st.text_input("Position / Role")
        department = st.text_input("Department")
        province = st.text_input("Province")
        review_period = st.text_input("Review Period", placeholder="Example: June 2026")
        reviewer = st.text_input("Reviewed By")

        st.markdown("### Performance Scores: 1 = Poor, 5 = Excellent")

        task_completion = st.slider("Task Completion", 1, 5, 3)
        attendance = st.slider("Attendance", 1, 5, 3)
        communication = st.slider("Communication", 1, 5, 3)
        research_contribution = st.slider("Research Contribution", 1, 5, 3)
        department_participation = st.slider("Department Participation", 1, 5, 3)
        protocol_discipline = st.slider("Protocol / Discipline", 1, 5, 3)
        documentation_contribution = st.slider("Documentation Contribution", 1, 5, 3)

        strengths = st.text_area("Strengths")
        areas_for_improvement = st.text_area("Areas for Improvement")
        recommendations = st.text_area("Recommendations")
        review_date = st.date_input("Review Date")

        submitted = st.form_submit_button("Save Performance Review")

        if submitted:
            overall_score = round((
                task_completion +
                attendance +
                communication +
                research_contribution +
                department_participation +
                protocol_discipline +
                documentation_contribution
            ) / 7, 2)

            insert_record("performance_reviews", {
                "person_name": person_name,
                "person_category": person_category,
                "position_or_role": position_or_role,
                "department": department,
                "province": province,
                "review_period": review_period,
                "reviewer": reviewer,
                "task_completion": task_completion,
                "attendance": attendance,
                "communication": communication,
                "research_contribution": research_contribution,
                "department_participation": department_participation,
                "protocol_discipline": protocol_discipline,
                "documentation_contribution": documentation_contribution,
                "overall_score": overall_score,
                "strengths": strengths,
                "areas_for_improvement": areas_for_improvement,
                "recommendations": recommendations,
                "review_date": str(review_date)
            })

            st.success("Performance review saved successfully.")
            st.rerun()

    st.markdown("---")
    st.subheader("Performance Dashboard")

    if not df_reviews.empty:
        col1, col2, col3 = st.columns(3)

        col1.metric("Reviews Completed", len(df_reviews))
        col2.metric("Average Score", round(df_reviews["overall_score"].mean(), 2))
        col3.metric("Highest Score", round(df_reviews["overall_score"].max(), 2))

        st.markdown("### Overall Performance by Member")

        chart_data = df_reviews[["person_name", "overall_score"]].groupby("person_name").mean().sort_values("overall_score", ascending=False)

        st.bar_chart(chart_data)

        st.markdown("### Performance by Category")

        category_data = df_reviews[["person_category", "overall_score"]].groupby("person_category").mean().sort_values("overall_score", ascending=False)

        st.bar_chart(category_data)

        st.markdown("### Full Performance Register")
        st.dataframe(df_reviews, use_container_width=True)

    else:
        st.info("No performance reviews captured yet.")

elif menu == "Office Control":
    st.header("AHV Office Control Centre")
    st.caption("Update tasks, projects, volunteer paperwork and IYK approval decisions.")

    control_tab1, control_tab2, control_tab3, control_tab4 = st.tabs([
        "Update Task",
        "Update Project",
        "Update Volunteer Paperwork",
        "Update IYK Approval"
    ])

    with control_tab1:
        st.subheader("Update Task Status")

        tasks = get_table("tasks")
        task_columns = get_columns("tasks")

        if tasks:
            df_tasks = pd.DataFrame(tasks, columns=task_columns)
            task_options = {
                f"{row['id']} - {row['task_title']}": row["id"]
                for _, row in df_tasks.iterrows()
            }

            selected_task = st.selectbox("Select Task", list(task_options.keys()))
            task_id = task_options[selected_task]

            selected_row = df_tasks[df_tasks["id"] == task_id].iloc[0]

            new_status = st.selectbox(
                "Task Status",
                ["Not Started", "In Progress", "Pending Review", "Completed", "On Hold"],
                index=["Not Started", "In Progress", "Pending Review", "Completed", "On Hold"].index(
                    selected_row["status"] if selected_row["status"] in ["Not Started", "In Progress", "Pending Review", "Completed", "On Hold"] else "Not Started"
                )
            )

            new_priority = st.selectbox(
                "Priority",
                ["Low", "Medium", "High", "Urgent"],
                index=["Low", "Medium", "High", "Urgent"].index(
                    selected_row["priority"] if selected_row["priority"] in ["Low", "Medium", "High", "Urgent"] else "Medium"
                )
            )

            new_notes = st.text_area("Notes", selected_row["notes"] or "")

            if st.button("Update Task"):
                update_record("tasks", task_id, {
                    "status": new_status,
                    "priority": new_priority,
                    "notes": new_notes
                })
                st.success("Task updated successfully.")
                st.rerun()
        else:
            st.info("No tasks available.")

    with control_tab2:
        st.subheader("Update Project Progress")

        projects = get_table("projects")
        project_columns = get_columns("projects")

        if projects:
            df_projects = pd.DataFrame(projects, columns=project_columns)
            project_options = {
                f"{row['id']} - {row['title']}": row["id"]
                for _, row in df_projects.iterrows()
            }

            selected_project = st.selectbox("Select Project", list(project_options.keys()))
            project_id = project_options[selected_project]

            selected_row = df_projects[df_projects["id"] == project_id].iloc[0]

            new_status = st.selectbox(
                "Project Status",
                ["Not Started", "In Progress", "Pending Review", "Completed", "On Hold"],
                index=["Not Started", "In Progress", "Pending Review", "Completed", "On Hold"].index(
                    selected_row["status"] if selected_row["status"] in ["Not Started", "In Progress", "Pending Review", "Completed", "On Hold"] else "Not Started"
                )
            )

            new_priority = st.selectbox(
                "Priority",
                ["Low", "Medium", "High", "Urgent"],
                index=["Low", "Medium", "High", "Urgent"].index(
                    selected_row["priority"] if selected_row["priority"] in ["Low", "Medium", "High", "Urgent"] else "Medium"
                )
            )

            new_notes = st.text_area("Project Notes", selected_row["notes"] or "")

            if st.button("Update Project"):
                update_record("projects", project_id, {
                    "status": new_status,
                    "priority": new_priority,
                    "notes": new_notes
                })
                st.success("Project updated successfully.")
                st.rerun()
        else:
            st.info("No projects available.")

    with control_tab3:
        st.subheader("Update Volunteer Paperwork")

        volunteers = get_table("volunteers")
        volunteer_columns = get_columns("volunteers")

        if volunteers:
            df_volunteers = pd.DataFrame(volunteers, columns=volunteer_columns)
            volunteer_options = {
                f"{row['id']} - {row['full_name']}": row["id"]
                for _, row in df_volunteers.iterrows()
            }

            selected_volunteer = st.selectbox("Select Volunteer", list(volunteer_options.keys()))
            volunteer_id = volunteer_options[selected_volunteer]

            selected_row = df_volunteers[df_volunteers["id"] == volunteer_id].iloc[0]

            paperwork_status = st.selectbox(
                "Paperwork Status",
                ["Pending", "Incomplete", "Complete"],
                index=["Pending", "Incomplete", "Complete"].index(
                    selected_row["paperwork_status"] if selected_row["paperwork_status"] in ["Pending", "Incomplete", "Complete"] else "Pending"
                )
            )

            nda_signed = st.selectbox("NDA Signed?", ["No", "Yes"], index=1 if selected_row["nda_signed"] == "Yes" else 0)
            volunteer_form_signed = st.selectbox("Volunteer Form Signed?", ["No", "Yes"], index=1 if selected_row["volunteer_form_signed"] == "Yes" else 0)
            ip_agreement_signed = st.selectbox("IP Agreement Signed?", ["No", "Yes"], index=1 if selected_row["ip_agreement_signed"] == "Yes" else 0)
            popia_consent_signed = st.selectbox("POPIA Consent Signed?", ["No", "Yes"], index=1 if selected_row["popia_consent_signed"] == "Yes" else 0)
            id_copy_received = st.selectbox("ID Copy Received?", ["No", "Yes"], index=1 if selected_row["id_copy_received"] == "Yes" else 0)

            iyk_review_status = st.selectbox(
                "IYK Review Status",
                ["Not Submitted", "Pending IYK Review", "Reviewed"],
                index=["Not Submitted", "Pending IYK Review", "Reviewed"].index(
                    selected_row["iyk_review_status"] if selected_row["iyk_review_status"] in ["Not Submitted", "Pending IYK Review", "Reviewed"] else "Not Submitted"
                )
            )

            notes = st.text_area("Volunteer Notes", selected_row["notes"] or "")

            if st.button("Update Volunteer Paperwork"):
                update_record("volunteers", volunteer_id, {
                    "paperwork_status": paperwork_status,
                    "nda_signed": nda_signed,
                    "volunteer_form_signed": volunteer_form_signed,
                    "ip_agreement_signed": ip_agreement_signed,
                    "popia_consent_signed": popia_consent_signed,
                    "id_copy_received": id_copy_received,
                    "iyk_review_status": iyk_review_status,
                    "notes": notes
                })
                st.success("Volunteer paperwork updated successfully.")
                st.rerun()
        else:
            st.info("No volunteers available.")

    with control_tab4:
        st.subheader("Update IYK Approval Decision")

        approvals = get_table("approvals")
        approval_columns = get_columns("approvals")

        if approvals:
            df_approvals = pd.DataFrame(approvals, columns=approval_columns)
            approval_options = {
                f"{row['id']} - {row['item_title']}": row["id"]
                for _, row in df_approvals.iterrows()
            }

            selected_approval = st.selectbox("Select Approval Item", list(approval_options.keys()))
            approval_id = approval_options[selected_approval]

            selected_row = df_approvals[df_approvals["id"] == approval_id].iloc[0]

            status = st.selectbox(
                "Approval Status",
                ["Pending", "Approved", "Rejected", "Needs Revision"],
                index=["Pending", "Approved", "Rejected", "Needs Revision"].index(
                    selected_row["status"] if selected_row["status"] in ["Pending", "Approved", "Rejected", "Needs Revision"] else "Pending"
                )
            )

            decision_date = st.text_input("Decision Date / Notes", selected_row["decision_date"] or "")
            notes = st.text_area("Approval Notes", selected_row["notes"] or "")

            if st.button("Update IYK Approval"):
                update_record("approvals", approval_id, {
                    "status": status,
                    "decision_date": decision_date,
                    "notes": notes
                })
                st.success("IYK approval updated successfully.")
                st.rerun()
        else:
            st.info("No approval records available.")

elif menu == "Archive Centre":

    st.header("AHV Archive & Documentation Centre")
    st.caption("Institutional memory, documentation, publications and preservation.")

    rows = get_table("archives")
    columns = get_columns("archives")

    df_archives = pd.DataFrame(rows, columns=columns) if rows else pd.DataFrame()

    tab1, tab2 = st.tabs([
        "Archive Repository",
        "Add Archive Record"
    ])

    with tab1:

        st.subheader("Archive Repository")

        if not df_archives.empty:

            search_term = st.text_input("Search Archive")

            if search_term:
                filtered = df_archives[
                    df_archives.astype(str)
                    .apply(lambda x: x.str.contains(search_term, case=False))
                    .any(axis=1)
                ]

                st.dataframe(filtered, use_container_width=True)

            else:
                st.dataframe(df_archives, use_container_width=True)

        else:
            st.info("No archived records available.")

    with tab2:

        st.subheader("Add Archive Item")

        title = st.text_input("Title")

        archive_category = st.selectbox(
            "Category",
            [
                "Publication",
                "Research",
                "Meeting Minutes",
                "Transcript",
                "Interview",
                "Photo",
                "Video",
                "Audio",
                "Legal",
                "Governance",
                "Collaboration",
                "Other"
            ]
        )

        department = st.text_input("Department")
        author_owner = st.text_input("Author / Owner")
        linked_project = st.text_input("Linked Project")

        archive_file = st.file_uploader(
            "Upload Archive File"
        )

        keywords = st.text_input(
            "Keywords (comma separated)"
        )

        confidentiality_level = st.selectbox(
            "Confidentiality",
            [
                "Public",
                "Internal",
                "Restricted",
                "Executive Only",
                "IYK Review Only"
            ]
        )

        approval_status = st.selectbox(
            "Approval Status",
            [
                "Draft",
                "Pending Review",
                "Approved",
                "Archived"
            ]
        )

        notes = st.text_area("Notes")

        if st.button("Archive Item"):

            file_path = ""

            if archive_file:
                file_path = save_uploaded_file(
                    archive_file,
                    "archives"
                )

            insert_record("archives", {
                "title": title,
                "archive_category": archive_category,
                "department": department,
                "author_owner": author_owner,
                "linked_project": linked_project,
                "file_path": file_path,
                "file_type": archive_file.type if archive_file else "",
                "keywords": keywords,
                "confidentiality_level": confidentiality_level,
                "approval_status": approval_status,
                "archive_date": str(date.today()),
                "notes": notes
            })

            st.success("Archive item saved.")
            st.rerun()

elif menu == "Reports":
    st.header("AHV Office Executive Report")
    st.caption("Generate a structured executive brief for AHV leadership and office review.")

    departments = get_table("departments")
    projects = get_table("projects")
    tasks = get_table("tasks")
    volunteers = get_table("volunteers")
    meetings = get_table("meetings")
    approvals = get_table("approvals")
    collaborations = get_table("collaborations")
    publications = get_table("publications")

    df_departments = pd.DataFrame(departments, columns=get_columns("departments")) if departments else pd.DataFrame()
    df_projects = pd.DataFrame(projects, columns=get_columns("projects")) if projects else pd.DataFrame()
    df_tasks = pd.DataFrame(tasks, columns=get_columns("tasks")) if tasks else pd.DataFrame()
    df_approvals = pd.DataFrame(approvals, columns=get_columns("approvals")) if approvals else pd.DataFrame()
    df_meetings = pd.DataFrame(meetings, columns=get_columns("meetings")) if meetings else pd.DataFrame()
    df_collaborations = pd.DataFrame(collaborations, columns=get_columns("collaborations")) if collaborations else pd.DataFrame()
    df_publications = pd.DataFrame(publications, columns=get_columns("publications")) if publications else pd.DataFrame()

    active_departments = len(df_departments[df_departments["status"] == "Active"]) if not df_departments.empty else 0
    pending_departments = len(df_departments[df_departments["approval_status"] == "Pending IYK Approval"]) if not df_departments.empty else 0
    projects_in_progress = len(df_projects[df_projects["status"] == "In Progress"]) if not df_projects.empty else 0
    urgent_tasks = len(df_tasks[df_tasks["priority"] == "Urgent"]) if not df_tasks.empty else 0
    pending_approvals = len(df_approvals[df_approvals["status"] == "Pending"]) if not df_approvals.empty else 0

    office_notes = st.text_area("Additional Office Notes", height=120)

    report = f"""
AFRICAN HIDDEN VOICES (AHV)
OFFICE EXECUTIVE BRIEF

Prepared by: AHV Office
System: AHV Office System Version 4

1. INSTITUTIONAL OVERVIEW

This report provides a structured summary of current AHV institutional activity captured through the AHV Office System. It reflects departments, projects, tasks, volunteers, meetings, approvals, collaborations and publications currently recorded by the office.

2. OPERATIONAL SNAPSHOT

Total Departments: {len(departments)}
Active Departments: {active_departments}
Pending Departments: {pending_departments}

Total Projects: {len(projects)}
Projects In Progress: {projects_in_progress}

Total Tasks: {len(tasks)}
Urgent Tasks: {urgent_tasks}

Total Volunteers: {len(volunteers)}
Total Meetings: {len(meetings)}
Total Collaborations: {len(collaborations)}
Total Publications: {len(publications)}

Pending IYK Approval Items: {pending_approvals}

3. GOVERNANCE AND APPROVAL MATTERS

All major institutional projects, collaborations, publications and departments requiring IYK approval must remain pending until reviewed and approved through the appropriate AHV protocol.

4. OFFICE PRIORITIES

Current office priorities should include:
- following up on pending IYK approvals;
- monitoring urgent tasks;
- supporting active departments;
- ensuring project owners submit updates;
- recording meeting decisions and action items;
- maintaining institutional records through the AHV Office System.

5. ADDITIONAL OFFICE NOTES

{office_notes}
"""

    st.text_area("Generated Executive Brief", report, height=500)

    st.download_button(
        label="Download Executive Brief",
        data=report,
        file_name="AHV_Office_Executive_Brief.txt",
        mime="text/plain"
    )

def save_uploaded_file(uploaded_file, folder):
    if uploaded_file is not None:
        file_path = f"uploads/{folder}/{uploaded_file.name}"

        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        return file_path

    return ""

