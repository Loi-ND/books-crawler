def test():
    ls = [1, 2, 3 , 4, 5, 6]
    for l in ls:
        yield l 
        yield l

for value in test():
    print(value)