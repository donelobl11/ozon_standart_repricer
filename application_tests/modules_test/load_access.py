from modules.loaded_data.load_access import load_api_keys_from_excel

if __name__ == "__main__":
    api_keys_list = load_api_keys_from_excel("application_tests/test_user_data/api_keys.xlsx")
    for item in api_keys_list:
        print(item)