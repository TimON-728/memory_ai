import json
import networkx as nx

def add_to_memory(key: str, conn: str, value: str, filename='memory.json') -> None:
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            data = json.load(file)
    except FileNotFoundError:
        data = {}

    data[key][value] = conn

    with open(filename, 'w', encoding='utf-8') as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


class LogicalObject:
    def __init__(self, value, connections):
        self.value = value
        self.connections = {}
        for key, value_1 in connections.items():
            self.connections[key] = value_1
    

def find_all_conn(query_obj: str, conn_gr: nx.DiGraph, visited: set) -> None | str:
    try:
        with open('memory.json', 'r', encoding='utf-8') as file:
            data = json.load(file)
            obj_1_data = data.get(query_obj, {})

            if (query_obj in visited) or (not obj_1_data):
                return
            
            visited.add(query_obj)

            obj_1 = LogicalObject(query_obj, obj_1_data)

            for key, value in obj_1.connections.items():
                conn_gr.add_edge(obj_1.value, key, relation=value)
                print(obj_1.value, value, key)

                find_all_conn(key, conn_gr, visited)

            return

    except FileNotFoundError:
        return "Ошибка: Файл memory.json не найден!"
    except json.JSONDecodeError:
        return "Ошибка: Файл поврежден и не является валидным JSON!"


def find_shortest_path(conn_gr: nx.DiGraph, query: list) -> tuple[bool, list]:
    try:
        if nx.has_path(conn_gr, source=query[1], target=query[2]):
            path = nx.shortest_path(conn_gr, source=query[1], target=query[2])
            relations = []
            strict_ops = ("<", ">", ">=", "<=")

            relations.append(path[0]) #Это нужно для последующей логики. Получается такая логика ["1"] -> ["1", "<", "2"] -> ["1", "<", "2", "<", "3"]
            for i in range(len(path)-1):
                v = path[i]
                u = path[i+1]
                relations.append(conn_gr[v][u]['relation'])
                relations.append(u)

            while len(relations) > 3:
                if "==" in relations: #== транзитивное правило, если 1 == А и В == А, то 1 == А
                    i = 0
                    while i < (len(relations)-1) and (len(relations) > 3):
                        if relations[i] == "==":
                            relations.remove(relations[i])
                            relations.remove(relations[i])
                        else:
                            i += 1

                elif any(relations.count(op) >= 2 for op in strict_ops):
                    cnt_of_repeat = 0
                    i = 0
                    while i < (len(relations)-3):
                        if relations[i] == relations[i+2]: #Одинаковые опператоры сравнения тоже транзитивны, если 1 < C и C < 3, то 1 < 3
                            relations.remove(relations[i])
                            relations.remove(relations[i])
                            cnt_of_repeat += 1
                        else:
                            i += 1

                    if cnt_of_repeat == 0:
                        break
                else:
                    break

            relations[-1] = query[2] #Так как последний узел - это точно наш запрос, но при условном [..."1", "==", "A"] А заменится на 1, то можно просто поменять

            return True, relations
            
        else:
            return False, []
    except:
        return False, []


def resolve_query(conn_gr: nx.DiGraph, query: list) -> tuple[nx.DiGraph, bool, str]:
    revers_conn = {
        "==": "==", 
        "!=": "!=", 
        ">": "<",
        ">=": "<=", 
        "<": ">",
        "<=": ">="}
    visited = set()

    find_all_conn(query[1], conn_gr, visited)
    has_shortest_path, relations = find_shortest_path(conn_gr, query)

    if has_shortest_path:
        if len(relations) == 3:
            add_to_memory(relations[0], relations[1], relations[2])
            add_to_memory(relations[2], revers_conn[relations[1]], relations[0])
            return conn_gr, True, f"{relations}, a"
        else:
            return conn_gr, False, f'Нет кратчайшего пути {relations}'
    else:
        return conn_gr, False, ""


def parser(query: list) -> str:
    if query[0] == '?':
        try:
            conn_gr = nx.DiGraph()
            conn_gr, has_shortest_path, relation = resolve_query(conn_gr, query)

            if has_shortest_path:
                return relation            
            else:
                reversed_gr = nx.reverse(conn_gr)

                conn_gr = nx.DiGraph()
                query[1], query[2] = query[2], query[1]

                conn_gr, has_shortest_path, relation = resolve_query(conn_gr, query)

                if has_shortest_path:
                    return relation
                
                else:
                    full_gr = nx.compose(conn_gr, reversed_gr)

                    conn_gr, has_shortest_path, relation = resolve_query(full_gr, query)

                    if has_shortest_path:
                        return relation
                    
                    else:
                        return 'Нет пути'
                    
        except FileNotFoundError:
            return "Ошибка: Файл memory.json не найден!"
        except json.JSONDecodeError:
            return "Ошибка: Файл поврежден и не является валидным JSON!"
    else:
        return "Запрос не по типу"