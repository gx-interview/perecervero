#!/usr/bin/env python
# coding: utf-8



import pandas as pd
import numpy as np

def calculate_product_totals(input, output):
    # Step 3.1 Load csv data from source.csv file
    df = pd.read_csv(input)
    
    # Step 3.2 Convert values in datetime column from timezone UTC to UTC+6
    df["Datetime"] = pd.to_datetime(df["Datetime"]) + pd.Timedelta(hours=6)
    
    # Step 3.3 Add new column - total - where
    # Step 3.3.1 Product A is an outright and, if product purity is "Pure",
    #            the total should therefore be calculated as amount x price
    
    # Is outright, so total is amount x price if product is Pure. Impurity will be handled later
    df["Total"] = np.where((df["Name"] == "ProductA"),
                df["Amount"] * df["Price"],
                -1)
    
    # Step 3.3.2 Product B is a diff and the total should be found by taking its respective
    #            Product A price (the one with matching timestamp) from the price of Product B given,
    #            before multiplying by the amount of Product B


    # Auxiliar table where, for each row with ProductB and its given Datetime, we get its Price and Amount,
    # as well as the Price of ProductA with the same Datetime
    aux_df = (df.loc[df["Name"] == "ProductB", ["Datetime", "Price", "Amount"]]
             .rename(columns={ "Price": "PriceB", "Amount":"AmountB"})        
             .merge(df.loc[df["Name"] == "ProductA", ["Datetime", "Price"]].rename(columns={ "Price": "PriceA"}),
              on="Datetime", how="left", validate="one_to_one", indicator=True)
         )

    # Check that given a ProductB and Datetime, the Datetime has a match with ProductA
    if not (aux_df["_merge"] == "both").all():
        raise ValueError("ProductA and ProductB do not have a 1:1 relationship with Datetime")
    
    # They have a 1:1 relationship so order for the ProductB is mantained in original table
    # Check that PriceB is a correct diff and so it is greater than PriceA
    if any(aux_df["PriceB"] <= aux_df["PriceA"]):
        raise ValueError("PriceB can not be less or equal than PriceA ")
        
    aux_df["Total"] = (aux_df["PriceB"] - aux_df["PriceA"]) * aux_df["AmountB"]
    df.loc[df["Name"] == "ProductB", "Total"] = aux_df["Total"].values
    
    # Step 3.3.3 If the Product purity is "Impure" prices should be reduced to 3/4 of its given value
    #            when calculating the total
        
    #Check that only posisble values are "Pure" and "Impure"
    valid_purity = ["Pure", "Impure"]
    if not set(valid_purity) == set(df["Purity"]):
        raise ValueError("Purity has values different than Pure or Impure")
    
    
    df["Total"] = np.where(df["Purity"] == "Pure",
                        df["Total"],
                        df["Total"] * 0.75
                        )
    df["Total"] = df["Total"].round(2)
    
    # Save the Datetime in result.csv file with the same format as source.csv file
    df["Datetime"] = df["Datetime"].dt.strftime('%Y-%m-%dT%H:%M:%S.%f').str[:-3]
    df.to_csv(output, index=False)
 
    print("File saved without errors")

if __name__ == "__main__":
    calculate_product_totals("source.csv", "result.csv")




