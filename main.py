import re
import pandas as pd
import streamlit as st

from student_module import (
    Student,
    PremiumStudent,
    create_student_dataframe,
    analyze_performance_data,
    filter_and_sort_students,
    create_performance_graph,
    process_numeric_data,
)

# Dictionary to store subjects and their fees
SUBJECT_FEES = {
    "Mathematics": 150,
    "English": 130,
    "Science": 160,
    "Physics": 170,
    "Chemistry": 170,
    "Biology": 165,
    "History": 120,
    "Geography": 125,
    "Computer Science": 180,
    "Economics": 140,
}


# Validate student ID input
def validate_student_id(student_id):
    student_id = student_id.strip()

    if not student_id:
        return False, "Student ID cannot be empty."

    if len(student_id) != 12:
        return False, f"Student ID must be exactly 12 characters. Current: {len(student_id)}"

    if not re.fullmatch(r"[A-Za-z0-9]{12}", student_id):
        return False, "Student ID must contain letters and numbers only."

    return True, "Valid"


# Validate student name input
def validate_student_name(name):
    name = name.strip()

    if not name:
        return False, "Student name cannot be empty."

    # Allows alphabets and spaces only
    if not re.fullmatch(r"[A-Za-z ]+", name):
        return False, "Student name must contain alphabets only."

    if len(name.replace(" ", "")) == 0:
        return False, "Student name cannot be blank."

    return True, "Valid"


# Create student object based on membership type
def register_student(student_id, name, age, grade_level, is_premium=False):
    if is_premium:
        return PremiumStudent(student_id, name, age, grade_level)
    return Student(student_id, name, age, grade_level)


# Calculate fee based on selected subjects
def calculate_total_fee(student, selected_subjects):
    subject_fees = {subject: SUBJECT_FEES[subject] for subject in selected_subjects}
    student.register_student(subject_fees)
    return student.calculate_fee()


# Prepare student details for display
def display_student_info(student, selected_subjects, fee_details):
    info = student.display_student_info()

    display_data = {
        "Student ID": info["Student ID"],
        "Name": info["Name"],
        "Age": info["Age"],
        "Grade Level": info["Grade Level"],
        "Student Type": info["Student Type"],
        "Selected Subjects": ", ".join(selected_subjects) if selected_subjects else "None",
        "Total Fee": f"RM{fee_details['total_fee']:.2f}",
        "Discount": f"{fee_details['discount_rate'] * 100:.0f}% (RM{fee_details['discount_amount']:.2f})",
        "Final Fee": f"RM{fee_details['final_fee']:.2f}",
    }

    if "Premium Discount" in info:
        display_data["Premium Discount"] = info["Premium Discount"]

    return display_data


def main():
    # Configure Streamlit page
    st.set_page_config(page_title="BrightMind Tuition Centre", page_icon="🏫", layout="wide")

    st.title("🏫 BrightMind Tuition Centre Management System")
    st.markdown("---")

    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Go to",
        ["Student Registration", "Data Analysis", "Performance Dashboard"]
    )

    # Store registered students in session state
    if "students" not in st.session_state:
        st.session_state.students = []

    # Page 1: Student Registration
    if page == "Student Registration":
        st.header("📝 Student Registration")

        with st.form("student_registration_form"):
            col1, col2 = st.columns([1.6, 1])

            with col1:
                student_id = st.text_input(
                    "Student ID (12 characters alphanumeric)",
                    max_chars=12,
                    placeholder="BM2024A1B2C3"
                )
                name = st.text_input(
                    "Student Name",
                    placeholder="Ali Ahmad"
                )
                age = st.number_input("Age", min_value=5, max_value=18, step=1)
                grade_level = st.selectbox("Grade Level", [f"Grade {i}" for i in range(1, 13)])
                is_premium = st.checkbox("Premium Membership (15% discount)")

            with col2:
                st.subheader("Select Subjects")
                selected_subjects = []

                for subject, fee in SUBJECT_FEES.items():
                    if st.checkbox(f"{subject} - RM{fee}", key=f"subject_{subject}"):
                        selected_subjects.append(subject)

            submit_button = st.form_submit_button("✅ Register Student")

        # Show fee summary for selected subjects
        if selected_subjects:
            st.subheader("💰 Selected Subject Fees")
            fee_df = pd.DataFrame(
                [{"Subject": subject, "Fee (RM)": SUBJECT_FEES[subject]} for subject in selected_subjects]
            )
            st.table(fee_df)

            subtotal = sum(SUBJECT_FEES[subject] for subject in selected_subjects)
            discount = subtotal * 0.15 if is_premium else 0
            final_total = subtotal - discount

            c1, c2, c3 = st.columns(3)
            c1.metric("Subtotal", f"RM{subtotal:.2f}")
            c2.metric("Discount", f"RM{discount:.2f}")
            c3.metric("Final Total", f"RM{final_total:.2f}")

        # Process registration when button is clicked
        if submit_button:
            try:
                valid_id, id_message = validate_student_id(student_id)
                valid_name, name_message = validate_student_name(name)

                if not valid_id:
                    st.error(id_message)
                elif not valid_name:
                    st.error(name_message)
                elif not selected_subjects:
                    st.error("Please select at least one subject.")
                else:
                    existing_ids = [student.student_id for student in st.session_state.students]

                    if student_id.strip() in existing_ids:
                        st.error(f"Student ID {student_id} already exists. Please use a different ID.")
                    else:
                        student = register_student(
                            student_id=student_id.strip(),
                            name=name.strip(),
                            age=age,
                            grade_level=grade_level,
                            is_premium=is_premium
                        )

                        fee_details = calculate_total_fee(student, selected_subjects)
                        st.session_state.students.append(student)

                        st.success(f"Student {name.strip()} registered successfully.")

                        st.subheader("📋 Registration Details")
                        student_info = display_student_info(student, selected_subjects, fee_details)
                        st.table(pd.DataFrame(student_info.items(), columns=["Field", "Value"]))

            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")

    # Page 2: Data Analysis
    elif page == "Data Analysis":
        st.header("📊 Student Data Analysis")

        if st.session_state.students:
            df = create_student_dataframe(st.session_state.students)

            st.subheader("Student Database")
            st.dataframe(df, use_container_width=True)

            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Filter and Sort")
                min_age = st.number_input("Minimum Age", min_value=5, max_value=18, value=5, key="min_age")
                max_age = st.number_input("Maximum Age", min_value=5, max_value=18, value=18, key="max_age")
                sort_by = st.selectbox(
                    "Sort by",
                    ["Total Fee", "Age", "Number of Subjects", "Final Fee"]
                )

                filtered_df = filter_and_sort_students(
                    df,
                    min_age=min_age,
                    max_age=max_age,
                    sort_by=sort_by
                )
                st.dataframe(filtered_df, use_container_width=True)

            with col2:
                st.subheader("Statistical Summary")
                analysis = analyze_performance_data(df)

                if analysis:
                    for key, value in analysis.items():
                        label = key.replace("_", " ").title()
                        if isinstance(value, float):
                            if "fee" in key or "revenue" in key:
                                st.metric(label, f"RM{value:.2f}")
                            else:
                                st.metric(label, f"{value:.2f}")
                        else:
                            st.metric(label, value)

            # Display NumPy results directly without button
            st.subheader("NumPy Array Processing")
            numeric_results = process_numeric_data(df["Total Fee"].values)

            if numeric_results:
                st.write("**Array:**", numeric_results["array"])
                st.write("**Shape:**", numeric_results["shape"])
                st.write("**Dimensions:**", numeric_results["dimensions"])
                st.write("**Data Type:**", numeric_results["data_type"])
                st.write("**Size:**", numeric_results["size"])
                st.write("**First 3 Elements:**", numeric_results["first_3_elements"])
                st.write("**Last 2 Elements:**", numeric_results["last_2_elements"])
                st.write("**Mean:**", f"RM{numeric_results['mean']:.2f}")
                st.write("**Median:**", f"RM{numeric_results['median']:.2f}")
                st.write("**Standard Deviation:**", f"RM{numeric_results['standard_deviation']:.2f}")
                st.write("**Total Sum:**", f"RM{numeric_results['total_sum']:.2f}")
                st.write("**Maximum:**", f"RM{numeric_results['maximum']:.2f}")
                st.write("**Minimum:**", f"RM{numeric_results['minimum']:.2f}")

            st.subheader("Matplotlib Graph")
            fig = create_performance_graph(df)
            st.pyplot(fig)

        else:
            st.warning("No students registered yet. Please register students first.")

    # Page 3: Performance Dashboard
    elif page == "Performance Dashboard":
        st.header("📈 Performance Dashboard")

        if st.session_state.students:
            df = create_student_dataframe(st.session_state.students)

            c1, c2, c3, c4 = st.columns(4)
            total_students = len(df)
            premium_count = len(df[df["Student Type"] == "Premium"])
            total_revenue = df["Final Fee"].sum()
            avg_fee = df["Final Fee"].mean()

            c1.metric("Total Students", total_students)
            c2.metric("Premium Members", premium_count)
            c3.metric("Total Revenue", f"RM{total_revenue:.2f}")
            c4.metric("Average Fee", f"RM{avg_fee:.2f}")

            st.subheader("Grade Distribution")
            grade_distribution = df.groupby("Grade Level").size().reset_index(name="Count")
            st.bar_chart(grade_distribution.set_index("Grade Level"))

            st.subheader("Subject Popularity")
            all_subjects = []
            for student in st.session_state.students:
                all_subjects.extend(student.subjects)

            if all_subjects:
                subject_counts = pd.Series(all_subjects).value_counts()
                st.bar_chart(subject_counts)

            st.subheader("Fee Comparison")
            fee_comparison = df[["Name", "Total Fee", "Final Fee"]].set_index("Name")
            st.line_chart(fee_comparison)

        else:
            st.warning("No dashboard data available yet. Please register students first.")

    st.markdown("---")
    st.caption("BrightMind Tuition Centre Management System")


if __name__ == "__main__":
    main()