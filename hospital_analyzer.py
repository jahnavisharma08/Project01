import pandas as pd
import matplotlib.pyplot as plt
import csv
from pathlib import Path



# BASE_DIR = Path(__file__).resolve().parent
# default_csv = BASE_DIR / "patients.csv"


# 1. Load CSV file
def load_data(file_name):
    try:
        data = pd.read_csv(
            file_name,
            sep=None,
            engine="python",
            skipinitialspace=True
        )
        data.columns = data.columns.str.strip()
        print("File loaded successfully!")
        return data

    except FileNotFoundError:
        print("File not found:", file_name)
        return None

    except pd.errors.EmptyDataError:
        print("The CSV file is empty.")
        return None

    except Exception as e:
        print("Error loading file:", e)
        return None


# 2. Clean and validate data
def clean_data(data):
    required_columns = [
        "Patient_ID", "Age", "Gender",
        "Department", "Admit_Date", "Discharge_Date"
    ]


    missing_columns = [
        col for col in required_columns if col not in data.columns
    ]

    if missing_columns:
        print("Missing columns:", missing_columns)
        return None

    data = data.copy()
    for column in data.select_dtypes(include="object"):
        data[column] = data[column].str.strip()

    # Remove duplicate patient records
    before = len(data)
    data = data.drop_duplicates(subset="Patient_ID")
    removed = before - len(data)

    if removed > 0:
        print("Duplicates removed:", removed)

    # Convert Age into numeric values
    data["Age"] = pd.to_numeric(data["Age"], errors="coerce")

    # Remove invalid ages
    data.loc[
        (data["Age"] < 0) | (data["Age"] > 120),
        "Age"
    ] = None

    # Convert dates
    data["Admit_Date"] = pd.to_datetime(
    data["Admit_Date"],
    format="%d-%m-%Y",
    errors="coerce")

    data["Discharge_Date"] = pd.to_datetime(
         data["Discharge_Date"],
         format="%d-%m-%Y",
         errors="coerce")

    # Remove records with invalid dates
    data = data.dropna(
        subset=["Admit_Date", "Discharge_Date"]
    )

    # Remove records with discharge before admission
    data = data[
        data["Discharge_Date"] >= data["Admit_Date"]
    ]

    # Fill missing department and gender
    data["Department"] = data["Department"].fillna("Unknown")
    data["Gender"] = data["Gender"].fillna("Unknown")

    # Fill missing ages with median
    missing_age = data["Age"].isna().sum()

    if missing_age > 0:
        median_age = data["Age"].median()

        if pd.isna(median_age):
            median_age = 0

        data["Age"] = data["Age"].fillna(median_age)

        print(
            "Missing Age filled with median:",
            format(median_age, ".2f")
        )

    # Calculate length of hospital stay
    data["Stay_Days"] = (
        data["Discharge_Date"] - data["Admit_Date"]
    ).dt.days

    return data.reset_index(drop=True)


# 3. Department-wise patient count
def show_department_count(data):
    counts = data.groupby("Department")["Patient_ID"].count()

    print("\nDepartment-wise Patient Count:")

    for department, count in counts.items():
        print(department, ":", count)

    print("Total patients:", len(data))


# 4. Gender-wise patient count
def show_gender_count(data):
    counts = data.groupby("Gender")["Patient_ID"].count()

    print("\nGender-wise Patient Count:")

    for gender, count in counts.items():
        print(gender, ":", count)


# 5. Function to display bar chart
def plot_bar_chart(labels, values, title, x_label, y_label):
    plt.figure(figsize=(7, 4))

    plt.bar(labels, values, color="steelblue")

    plt.title(title)
    plt.xlabel(x_label)
    plt.ylabel(y_label)

    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.show()


# 6. Length of hospital stay
def show_length_of_stay(data):
    print("\nLength of Stay for Each Patient:")

    for _, row in data.iterrows():
        print(
            str(row["Patient_ID"]),
            ":",
            row["Stay_Days"],
            "days"
        )

    average_stay = data["Stay_Days"].mean()

    print(
        "\nAverage Length of Stay:",
        format(average_stay, ".2f"),
        "days"
    )

    department_stay = data.groupby(
        "Department"
    )["Stay_Days"].mean()

    plot_bar_chart(
        department_stay.index,
        department_stay.values,
        "Average Length of Stay by Department",
        "Department",
        "Average Stay (Days)"
    )


# 7. Group patients according to age
def get_age_groups(data):
    groups = pd.cut(
        data["Age"],
        bins=[-1, 40, 60, 120],
        labels=["0-40", "41-60", "61+"]
    )

    return groups.value_counts().reindex(
        ["0-40", "41-60", "61+"],
        fill_value=0
    )


# 8. Display stay and age group analysis
def show_stay_and_age_groups(data):
    average_stay = data["Stay_Days"].mean()

    print(
        "\nAverage Length of Stay:",
        format(average_stay, ".2f"),
        "days"
    )

    age_counts = get_age_groups(data)

    print("\nPatients by Age Group:")

    for label, count in age_counts.items():
        print(label, ":", count)

    plot_bar_chart(
        age_counts.index,
        age_counts.values,
        "Patients by Age Group",
        "Age Group",
        "Number of Patients"
    )

    print("Age group bar chart displayed successfully.")


# 9. Display menu
def show_menu():
    print("\n===== Hospital Patient Data Analyzer =====")
    print("1. Department Count")
    print("2. Length of Stay")
    print("3. Stay and Age Groups")
    print("4. Gender Count")
    print("5. Exit")


# 10. Main function
def main():
    file_name = input(
        "Enter CSV file name (press Enter for patients.csv): "
    ).strip()

    if file_name == "":
        file_name = "patients.csv"

    raw_data = load_data(file_name)

    if raw_data is None:
        return

    data = clean_data(raw_data)

    if data is None:
        return

    if data.empty:
        print("No valid patient records found.")
        return

    print("\nData cleaning completed successfully!")
    print("Total valid records:", len(data))

    while True:
        show_menu()

        choice = input("\nEnter your choice (1-5): ").strip()

        if choice == "1":
            show_department_count(data)

        elif choice == "2":
            show_length_of_stay(data)

        elif choice == "3":
            show_stay_and_age_groups(data)

        elif choice == "4":
            show_gender_count(data)

        elif choice == "5":
            print("\nThank you for using Hospital Patient Data Analyzer!")
            print("Goodbye!")
            break

        else:
            print("Invalid choice! Please enter a number from 1 to 5.")


# Execute program
if __name__ == "__main__":
    main()

