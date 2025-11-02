def print_all_keys(dictionary):
    for key, value in dictionary.items():
        print(key)
        if isinstance(value, dict):
            print("---------------------")
            print_all_keys(value)

# Example usage:
my_nested_dict = {
    "level1_key1": "value1",
    "level1_key2": {
        "level2_key1": "value2",
        "level2_key2": {
            "level3_key1": "value3"
        }
    },
    "level1_key3": "value4"
}

print_all_keys(my_nested_dict)