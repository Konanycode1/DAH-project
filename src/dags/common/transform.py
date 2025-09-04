import os.path
from datetime import datetime
import io
import pandas as pd


DATA_DIR = "data"
RAW_DATA_DIR = os.path.join(DATA_DIR, "raw_data")
CLEANED_DATA_DIR = os.path.join(DATA_DIR, "cleaned_data")

# Chargement des données
def load_dataset(file_path: str, file_type: str) -> pd.DataFrame:
    file_type = file_type.lower()

    if file_type == "csv":
        return pd.read_csv(file_path)
    elif file_type in ["xls", "xlsx", "excel"]:
        return pd.read_excel(file_path)
    elif file_type == "parquet":
        return pd.read_parquet(file_path)
    else:
        raise ValueError(f"Type de fichier non supporté: {file_type}")

# Exploration des données
def explore_dataframe(df: pd.DataFrame, n: int = 5):
    # Détection des types orientés
    types_orientes = {}
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            types_orientes[col] = "numérique"
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            types_orientes[col] = "date/temps"
        elif df[col].nunique() < df.shape[0] * 0.05:  # < 5% des valeurs uniques
            types_orientes[col] = "catégorielle"
        else:
            types_orientes[col] = "texte"

    exploration = {

        "shape": df.shape,  # (lignes, colonnes)
        "dtypes_pandas": df.dtypes.to_dict(),
        "dtypes_orientes": types_orientes,
        "missing_values": df.isnull().sum().to_dict(),
        "unique_values": df.nunique().to_dict(),
        "head": df.head(n).to_dict(orient="records")
    }
    return exploration

# Nettoyage des données
def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Nettoyage des noms de colonnes
    df.columns = (
        df.columns.str.strip()
                  .str.lower()
                  .str.replace(r"\s+", "_", regex=True)
                  .str.replace(r"[^a-z0-9_]", "", regex=True)
    )

    # Conversion des colonnes texte en string minuscule
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].astype(str).str.lower().str.strip()

    return df

# Vérification des valeurs nulles et négatives
def check_nulls(df: pd.DataFrame, column: str):
    if column not in df.columns:
        raise ValueError(f"La colonne '{column}' n'existe pas dans le DataFrame.")

    total_nulls = df[column].isnull().sum()
    percent_nulls = total_nulls / len(df) * 100

    # Vérification des valeurs nulles
    if total_nulls == 0:
        return 0
    else:
        print(f"Colonne : {column}")
        print(f"Valeurs nulles : {total_nulls} / {len(df)} ({percent_nulls:.2f}%) ⚠️")

    # Vérification des valeurs négatives si numérique
    if pd.api.types.is_numeric_dtype(df[column]):
        negative_count = (df[column] < 0).sum()
        if negative_count > 0:
            return(f"⚠️ Attention : {negative_count} valeur(s) négative(s) détectée(s) dans '{column}'")
        else:
            return 0
 

# Remplissage des valeurs nulles et conversion de type
def fill_nulls(df: pd.DataFrame, column: str, fill_value, convert_type: str = None):
    if column not in df.columns:
        raise ValueError(f"La colonne '{column}' n'existe pas dans le DataFrame.")

    # Remplacement des valeurs nulles directement
    df[column] = df[column].fillna(fill_value)

    # Conversion du type si demandé
    if convert_type is not None:
        df[column] = df[column].astype(convert_type)
# Suppression des lignes avec des valeurs spécifiques ou négatives
def drop_rows_by_value_or_negative(df: pd.DataFrame, column: str, value=None) -> None:
    if column not in df.columns:
        raise ValueError(f"La colonne '{column}' n'existe pas dans le DataFrame.")

    initial_len = len(df)

    # Filtre pour les valeurs spécifiques
    mask_value = df[column] == value if value is not None else pd.Series(False, index=df.index)

    # Filtre pour les valeurs négatives si numérique
    if pd.api.types.is_numeric_dtype(df[column]):
        mask_negative = df[column] < 0
    else:
        mask_negative = pd.Series(False, index=df.index)

    # Combiner les deux masques
    mask_to_drop = mask_value | mask_negative

    # Supprimer en place
    df.drop(df[mask_to_drop].index, inplace=True)
    removed = initial_len - len(df)

    print(f"✅ {removed} ligne(s) supprimée(s) dans la colonne '{column}'")

def drop_duplicates_inplace(df: pd.DataFrame, columns: list):
    initial_len = len(df)
    df.drop_duplicates(subset=columns, keep="first", inplace=True)
    removed = initial_len - len(df)
    print(f"✅ {removed} doublon(s) supprimé(s) sur les colonnes {columns}")

# transform products
def  transform_clients(date: datetime):
    #recu le dernier fichier ajouter a la date d'aujourd'hui
    # client 
    base_folder = os.path.join(f"{RAW_DATA_DIR}/clients")
    # client 
    file_path = os.path.join(base_folder,str(date.year),f"{date.month}",f"{date.day}.csv")
    print(file_path)
    if not os.path.exists(file_path):
        print(f"[INFO] Le fichier pour la date {date.strftime('%Y-%m-%d')} n'est pas encore disponible : {file_path}")
        return
    #load dataset
    df_clients = load_dataset(file_path, "csv")
    # print("clinets: ",df_clients)
    #explore dataframe
    exploration = explore_dataframe(df_clients)
    # print("Exploration des données clients :", exploration)

    #clean dataframe
    df_clients_cleaned = clean_dataframe(df_clients)
    print("Données clients nettoyées :", df_clients_cleaned.head())

    #check nulls
    for col in df_clients_cleaned.columns:
            null_count = check_nulls(df_clients_cleaned, col)
            if null_count != 0:
                return(f"{col} : {null_count}")
            else:
                print(f"{col} : aucune valeur nulle")
    
    # Verification des valeurs négatives dans les colonnes numériques
    for col in df_clients_cleaned.select_dtypes(include=["number"]).columns:
            negative_check = check_nulls(df_clients_cleaned, col)
            if negative_check != 0:
                return(f"{col} : {negative_check}")
            else:
                print(f"{col} : aucune valeur négative")
    # suppression des doublons
    drop_duplicates_inplace(df_clients_cleaned, ["customer_id", "email"])
    # enregistrer le dataframe nettoyé
    os.makedirs(f"{CLEANED_DATA_DIR}/clients/{date.year}/{date.month}", exist_ok=True)
    cleaned_file_path = os.path.join(f"{CLEANED_DATA_DIR}/clients/{date.year}/{date.month}", f"{date.day}.csv")
    df_clients_cleaned.to_csv(cleaned_file_path, index=False)
    print(f"Données clients nettoyées enregistrées dans : {cleaned_file_path}")

# transformation des produits   
def  transform_product(date: datetime):
    #recu le dernier fichier ajouter a la date d'aujourd'hui
    # client 
    base_folder = os.path.join(f"{RAW_DATA_DIR}/products")
    # client 
    file_path = os.path.join(base_folder,str(date.year),f"{date.month}",f"{date.day}.csv")
    print(file_path)
    if not os.path.exists(file_path):
        print(f"[INFO] Le fichier pour la date {date.strftime('%Y-%m-%d')} n'est pas encore disponible : {file_path}")
        return
    #load dataset
    df_clients = load_dataset(file_path, "csv")
    # print("clinets: ",df_clients)
    #explore dataframe
    exploration = explore_dataframe(df_clients)
    # print("Exploration des données clients :", exploration)

    #clean dataframe
    df_clients_cleaned = clean_dataframe(df_clients)
    print("Données clients nettoyées :", df_clients_cleaned.head())

    #check nulls
    for col in df_clients_cleaned.columns:
            null_count = check_nulls(df_clients_cleaned, col)
            if null_count != 0:
                return(f"{col} : {null_count}")
            else:
                print(f"{col} : aucune valeur nulle")
    
    # Verification des valeurs négatives dans les colonnes numériques
    for col in df_clients_cleaned.select_dtypes(include=["number"]).columns:
            negative_check = check_nulls(df_clients_cleaned, col)
            if negative_check != 0:
                return(f"{col} : {negative_check}")
            else:
                print(f"{col} : aucune valeur négative")
    # suppression des doublons
    drop_duplicates_inplace(df_clients_cleaned, ["product_id", "product_name"])
    # enregistrer le dataframe nettoyé
    os.makedirs(f"{CLEANED_DATA_DIR}/products/{date.year}/{date.month}", exist_ok=True)
    cleaned_file_path = os.path.join(f"{CLEANED_DATA_DIR}/products/{date.year}/{date.month}", f"{date.day}.csv")
    df_clients_cleaned.to_csv(cleaned_file_path, index=False)
    print(f"Données clients nettoyées enregistrées dans : {cleaned_file_path}")

# transform orders
def  transform_order(date: datetime):
    #recu le dernier fichier ajouter a la date d'aujourd'hui
    # client 
    base_folder = os.path.join(f"{RAW_DATA_DIR}/orders")
    # client 
    file_path = os.path.join(base_folder,str(date.year),f"{date.month}",f"{date.day}.csv")
    print(file_path)
    if not os.path.exists(file_path):
        print(f"[INFO] Le fichier pour la date {date.strftime('%Y-%m-%d')} n'est pas encore disponible : {file_path}")
        return
    #load dataset
    df_clients = load_dataset(file_path, "csv")
    # print("clinets: ",df_clients)
    #explore dataframe
    exploration = explore_dataframe(df_clients)
    # print("Exploration des données clients :", exploration)

    #clean dataframe
    df_clients_cleaned = clean_dataframe(df_clients)
    print("Données clients nettoyées :", df_clients_cleaned.head())

    #check nulls
    for col in df_clients_cleaned.columns:
            null_count = check_nulls(df_clients_cleaned, col)
            if null_count != 0:
                return(f"{col} : {null_count}")
            else:
                print(f"{col} : aucune valeur nulle")
    
    # Verification des valeurs négatives dans les colonnes numériques
    for col in df_clients_cleaned.select_dtypes(include=["number"]).columns:
            negative_check = check_nulls(df_clients_cleaned, col)
            if negative_check != 0:
                return(f"{col} : {negative_check}")
            else:
                print(f"{col} : aucune valeur négative")
    # suppression des doublons
    drop_duplicates_inplace(df_clients_cleaned, ["order_id","order_date","product_id", "customer_id"])
    # enregistrer le dataframe nettoyé
    os.makedirs(f"{CLEANED_DATA_DIR}/orders/{date.year}/{date.month}", exist_ok=True)
    cleaned_file_path = os.path.join(f"{CLEANED_DATA_DIR}/orders/{date.year}/{date.month}", f"{date.day}.csv")
    df_clients_cleaned.to_csv(cleaned_file_path, index=False)
    print(f"Données clients nettoyées enregistrées dans : {cleaned_file_path}")


if __name__=="__main__":

    transform_order(datetime.strptime("2024-05-7", "%Y-%m-%d"))
    transform_clients(datetime.strptime("2024-05-7", "%Y-%m-%d"))
    transform_product(datetime.strptime("2024-05-7", "%Y-%m-%d"))

    print("Module de transformation prêt à être utilisé.")
