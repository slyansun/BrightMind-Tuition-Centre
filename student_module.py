import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# Base class for regular students
class Student:
    # Magic method: constructor
    def __init__(self, student_id, name, age, grade_level):
        self.student_id = student_id
        self.name = name
        self.age = age
        self.grade_level = grade_level
        self.subjects = []
        self.fees = {}

    # Register selected subjects and their fees
    def register_student(self, subjects_with_fees):
        self.subjects = list(subjects_with_fees.keys())
        self.fees = subjects_with_fees
        return f"Student {self.name} registered for subjects: {', '.join(self.subjects)}"

    # Function overloading concept using default parameter
    def calculate_fee(self, discount_rate=0):
        total_fee = sum(self.fees.values())
        discount_amount = total_fee * discount_rate
        final_fee = total_fee - discount_amount

        return {
            "total_fee": total_fee,
            "discount_rate": discount_rate,
            "discount_amount": discount_amount,
            "final_fee": final_fee,
        }

    # Return student information in dictionary format
    def display_student_info(self):
        return {
            "Student ID": self.student_id,
            "Name": self.name,
            "Age": self.age,
            "Grade Level": self.grade_level,
            "Student Type": "Regular",
            "Subjects Enrolled": ", ".join(self.subjects) if self.subjects else "None",
        }

    # Magic method: string representation of object
    def __str__(self):
        return f"Student(ID: {self.student_id}, Name: {self.name}, Grade: {self.grade_level})"

    # Magic method: operator overloading using +
    def __add__(self, other):
        if isinstance(other, Student):
            combined_total = self.calculate_fee()["total_fee"] + other.calculate_fee()["total_fee"]
            return (
                f"Combined total fee for {self.name} and {other.name}: "
                f"RM{combined_total:.2f}"
            )
        raise TypeError("Can only add Student objects")


# Subclass using inheritance
class PremiumStudent(Student):
    def __init__(self, student_id, name, age, grade_level, membership_type="Premium"):
        super().__init__(student_id, name, age, grade_level)
        self.membership_type = membership_type
        self.premium_discount = 0.15

    # Overridden method for premium fee calculation
    def calculate_fee(self, discount_rate=None):
        if discount_rate is None:
            discount_rate = self.premium_discount
        else:
            discount_rate += self.premium_discount

        return super().calculate_fee(discount_rate)

    # Add premium information to student details
    def display_student_info(self):
        info = super().display_student_info()
        info["Student Type"] = self.membership_type
        info["Premium Discount"] = f"{self.premium_discount * 100:.0f}%"
        return info

    # Magic method: string representation for premium student
    def __str__(self):
        return (
            f"PremiumStudent(ID: {self.student_id}, Name: {self.name}, "
            f"Grade: {self.grade_level}, Membership: {self.membership_type})"
        )


# Create Pandas DataFrame from list of student objects
def create_student_dataframe(students_list):
    data = []

    for student in students_list:
        fee_info = student.calculate_fee()
        data.append({
            "Student ID": student.student_id,
            "Name": student.name,
            "Age": student.age,
            "Grade Level": student.grade_level,
            "Number of Subjects": len(student.subjects),
            "Total Fee": fee_info["total_fee"],
            "Discount Amount": fee_info["discount_amount"],
            "Final Fee": fee_info["final_fee"],
            "Student Type": "Premium" if isinstance(student, PremiumStudent) else "Regular",
        })

    return pd.DataFrame(data)


# Perform simple statistical analysis using Pandas
def analyze_performance_data(df):
    if df.empty:
        return None

    return {
        "total_students": len(df),
        "premium_students": len(df[df["Student Type"] == "Premium"]),
        "regular_students": len(df[df["Student Type"] == "Regular"]),
        "average_age": df["Age"].mean(),
        "average_subjects": df["Number of Subjects"].mean(),
        "total_revenue": df["Final Fee"].sum(),
        "average_fee": df["Final Fee"].mean(),
        "max_fee": df["Final Fee"].max(),
        "min_fee": df["Final Fee"].min(),
    }


# Filter by age and sort student records
def filter_and_sort_students(df, min_age=None, max_age=None, sort_by="Total Fee"):
    filtered_df = df.copy()

    if min_age is not None:
        filtered_df = filtered_df[filtered_df["Age"] >= min_age]

    if max_age is not None:
        filtered_df = filtered_df[filtered_df["Age"] <= max_age]

    return filtered_df.sort_values(by=sort_by, ascending=False)


# Create one Matplotlib graph for fee comparison
def create_performance_graph(df):
    fig, ax = plt.subplots(figsize=(10, 5))

    ax.bar(df["Name"], df["Final Fee"])
    ax.set_xlabel("Student Name")
    ax.set_ylabel("Final Fee (RM)")
    ax.set_title("Final Fee by Student")
    ax.tick_params(axis="x", rotation=45)

    plt.tight_layout()
    return fig


# Process fee data using NumPy
def process_numeric_data(student_fees):
    fees_array = np.array(student_fees)

    if fees_array.size == 0:
        return None

    return {
        "array": fees_array,
        "shape": fees_array.shape,
        "dimensions": fees_array.ndim,
        "data_type": str(fees_array.dtype),
        "size": fees_array.size,
        "first_3_elements": fees_array[:3].tolist(),
        "last_2_elements": fees_array[-2:].tolist(),
        "mean": float(np.mean(fees_array)),
        "median": float(np.median(fees_array)),
        "standard_deviation": float(np.std(fees_array)),
        "total_sum": float(np.sum(fees_array)),
        "maximum": float(np.max(fees_array)),
        "minimum": float(np.min(fees_array)),
    }