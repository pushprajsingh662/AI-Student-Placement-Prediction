
import pandas as pd

for file_name in ["train.csv", "test.csv", "validation.csv"]:
    file_path = f"data/{file_name}"

    print("\n" + "=" * 40)
    print("FILE:", file_name)

    df = pd.read_csv(file_path)

    print("Dataset shape:", df.shape)
    print("Columns:", df.columns.tolist())
    print("\nFirst 3 rows:")
    print(df.head(3).to_string(index=False))

    print("\nMissing values:")
    print(df.isnull().sum().to_string())
