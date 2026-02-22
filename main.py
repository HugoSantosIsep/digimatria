import pandas as pd
import xarray as xr

# Image data
df_image = pd.read_csv("dataset_image.csv")

df_image =df_image.drop("ImagePath", axis=1)
df_image =df_image.drop("FacadeRoofID", axis=1)
df_image =df_image.drop("Coordinates", axis=1)
df_image =df_image.drop("Coordinates (x,y)", axis=1)

# Copernicos data
ds = xr.open_dataset("Valadares_Jan_Jun_2025_Master.nc", engine="netcdf4")

df = ds.to_dataframe().reset_index()

df.to_csv("copernicus.csv", index=False)




df_one_encoded = pd.get_dummies(df_image['AnomalyType'], dtype=int)

df_image = df_image.drop("AnomalyType", axis=1)
print(df_one_encoded)

df_final = pd.concat([df_one_encoded, df_image], axis=1)

print(df_final)

