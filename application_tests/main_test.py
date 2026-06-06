from modules.loaded_data.load_access import load_api_keys_from_excel
from modules.loaded_data.load_parsing_data import load_data_from_excel

def main():
    # Подгрузка данных для работы
    access_keys = load_api_keys_from_excel("application_tests/test_user_data/api_keys.xlsx")
    loaded_data = load_data_from_excel("application_tests/test_user_data/data.xlsx")



if __name__ == "__main__":
    main()