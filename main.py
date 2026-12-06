from parser import parser

query = input("Введите пример: ")
result = list(query.split())
            
print('Думаю...')

print(parser(result))