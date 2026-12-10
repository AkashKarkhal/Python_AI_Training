import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus

#*! DATA EXTRACTION....
def extract():
    df1 = pd.read_csv("data/customer_orders.csv")
    df2 = pd.read_csv("data/customer_orders_day2.csv")

    df = pd.concat([df1, df2], ignore_index=True)

    print("Data Extracted Successfully")

    return df

#*! VALIDATION OF EACH RECORDS FORMAT....
def validate(df):

    rejected_df = pd.DataFrame()

    duplicate_order = df[df["Order_ID"].duplicated()].copy()
    duplicate_order["Reject_Reason"] = "Duplicate Order ID"

    rejected_df = pd.concat(
        [rejected_df, duplicate_order],
        ignore_index=True
    )

    email_mask = df["Email"].str.contains(
        r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$',
        regex=True,
        na=False
    )

    invalid_email = df[~email_mask].copy()
    invalid_email["Reject_Reason"] = "Invalid Email"

    rejected_df = pd.concat(
        [rejected_df, invalid_email],
        ignore_index=True
    )

    # Add remaining validations here

    rejected_df = rejected_df.drop_duplicates()

    rejected_df.to_csv(
        "data/rejected_records.csv",
        index=False
    )

    print("Rejected file created")

    return df


#*! DATA CLEANING....
def clean(df):

    email_mask = df["Email"].str.contains(
        r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$',
        regex=True,
        na=False
    )

    date_mask = pd.to_datetime(
        df["Order_Date"],
        errors="coerce"
    ).notna()

    df["Quantity"] = pd.to_numeric(
        df["Quantity"],
        errors="coerce"
    )

    df["Unit_Price"] = pd.to_numeric(
        df["Unit_Price"],
        errors="coerce"
    )

    df = df.drop_duplicates(
        subset=["Order_ID"]
    )

    df = df[email_mask]

    df = df[date_mask]

    df = df[
        (df["Product_Category"].notna()) &
        (df["Product_Category"] != "-")
    ]

    df = df[df["Quantity"] >= 0]

    df = df[df["Unit_Price"] > 0]

    df = df[df["State"].notna()]

    df = df[
        df["Customer_Name"].str.len() <= 30
    ]

    print("Cleaning Completed")

    return df



#*! ADDING NEW DERIVED COLUMN....
def customer_segment(amount):

    if amount >= 50000:
        return "Premium"

    elif amount >= 20000:
        return "Gold"

    elif amount >= 5000:
        return "Silver"

    else:
        return "Standard"
    
 
#*! DATA TRANSFORMATION....    
def transform(df):

    df["order_amount"] = (
        df["Quantity"] *
        df["Unit_Price"]
    )

    df["customer_segment"] = (
        df["order_amount"]
        .apply(customer_segment)
    )

    print("Transformation Completed")

    return df 


#*! LOAD THE DATA INTO SQL....
def load(df):

    password = quote_plus("cfg@12345678")

    engine = create_engine(
        f"mysql+pymysql://root:{password}@localhost/practiceset"
    )

    df.to_csv(
        "data/customer_orders_cleaned.csv",
        index=False
    )

    df.to_sql(
        "customer_orders",
        con=engine,
        if_exists="replace",
        index=False
    )

    print("Data Loaded Successfully")   
    
    
    
#*! RUN THE ETL PIPELINE....    
def etl_pipeline():

    df = extract()

    df = validate(df)

    df = clean(df)

    df = transform(df)

    load(df)

    print("ETL Pipeline Completed Successfully")    
    
    
if __name__ == "__main__":
    etl_pipeline()    