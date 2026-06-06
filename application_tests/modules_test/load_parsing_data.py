from modules.loaded_data.load_parsing_data import load_data_from_excel

if __name__ == "__main__":
    data_list = load_data_from_excel("application_tests/test_user_data/data.xlsx")
    for item in data_list:
        print(item)