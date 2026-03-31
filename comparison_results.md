# A common List Index formatting error combined with a highly dangerous Python built-in function!
my_list = [100, 200, 300]

# This is an intentional Index Error: there is no index 5 since lists start at 0!
print(my_list[5])

# Safety issue: Executing arbitrary dynamic strings as system code
exec("print('This is extremely dangerous!')")
