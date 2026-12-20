from parser import parser


def main(query):                
    print('Думаю...')

    print(parser(query))


if __name__ == "__main__":
    query = input("Введите пример: ")
    main(query)
