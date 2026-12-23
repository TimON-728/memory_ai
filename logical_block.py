import json
import networkx as nx

RULES_REGISTRY = {
    "==": {
        "reverse": "==",
        "can_combine_with": {
            "==": "==",
            ">": ">",
            "<": "<",
            ">=": ">=",
            "<=": "<=",
            "is_a": "is_a",
            "part_of": "part_of",
            "has_instance": "has_instance",
            "contains": "contains"
        }
    },
    ">": {
        "reverse": "<",
        "can_combine_with": {">": ">", ">=": ">", "==": ">"}
    },
    ">=": {
        "reverse": "<=",
        "can_combine_with": {">=": ">=", ">": ">", "==": ">="}
    },
    "<": {
        "reverse": ">",
        "can_combine_with": {"<": "<", "<=": "<", "==": "<"}
    },
    "<=": {
        "reverse": ">=",
        "can_combine_with": {"<=": "<=", "<": "<", "==": "<="}
    },
    "is_a": {
        "reverse": "has_instance",
        "can_combine_with": {"is_a": "is_a", "==": "is_a"}
    },
    "has_instance": {
        "reverse": "is_a",
        "can_combine_with": {
            "has_instance": "has_instance",
            "==": "has_instance"
        }
    },
    "part_of": {
        "reverse": "contains",
        "can_combine_with": {"part_of": "part_of", "==": "part_of"}
    },
    "contains": {
        "reverse": "part_of",
        "can_combine_with": {
            "contains": "contains",
            "==": "contains"
        }
    }
}

# logical_block.py
# Здесь определяются функции для работы с памятью и графами, которые используются в операторах логики.
# 1. add_to_memory      — запись факта в JSON
# 2. find_all_conn      — построение графа из памяти
# 3. find_shortest_path — поиск и сокращение пути
# 4. resolve_query      — обработка запроса (прямой/обратный/склейка)


def add_to_memory(key: str, conn: str | None, value: str, filename='memory.json') -> None:
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            data = json.load(file)
    except FileNotFoundError:
        data = {}

    data.setdefault(key, {})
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

                find_all_conn(key, conn_gr, visited)

            return

    except FileNotFoundError:
        return "Ошибка: Файл memory.json не найден!"
    except json.JSONDecodeError:
        return "Ошибка: Файл поврежден и не является валидным JSON!"


def take_shortcut(conn_gr: nx.DiGraph, path: list) -> list:
    relations = []
    
    relations.append(path[0]) #Это нужно для последующей логики. Получается такая логика ["1"] -> ["1", "<", "2"] -> ["1", "<", "2", "<", "3"]
    for i in range(len(path)-1):
        v = path[i]
        u = path[i+1]
        relations.append(conn_gr[v][u]['relation'])
        relations.append(u)

    return relations


def find_shortest_path(conn_gr: nx.DiGraph, query: list) -> tuple[bool, list]:
    try:
        if nx.has_path(conn_gr, source=query[1], target=query[2]):
            path = nx.shortest_path(conn_gr, source=query[1], target=query[2])

            relations = take_shortcut(conn_gr, path)

            while len(relations) > 3:
                cnt_of_repeat = 0
                i = 0
                while i < (len(relations)-3):
                    if (relations[i] in RULES_REGISTRY) and (relations[i+2] in RULES_REGISTRY[relations[i]]["can_combine_with"]): #Заменяем два опператора и переменную между ними на другой из can_combine_with
                        result_op = RULES_REGISTRY[relations[i]]["can_combine_with"][relations[i+2]]

                        relations[i] = result_op
                        del relations[i+2]
                        del relations[i+1]
                        
                        cnt_of_repeat += 1
                    else: 
                        i += 1

                if cnt_of_repeat == 0:
                    break

            relations[-1] = query[2] #Так как последний узел - это точно наш запрос, но при условном [..."1", "==", "A"] А заменится на 1, то можно просто поменять

            return True, relations
            
        else:
            return False, []
    except nx.NetworkXNoPath:
        return False, []
    except Exception as e:
        print(f"Ошибка ({type(e).__name__}): {e}")
        return False, []
    

def resolve_query(conn_gr: nx.DiGraph, query: list) -> tuple[nx.DiGraph, bool, str]:
    visited = set()

    find_all_conn(query[1], conn_gr, visited)
    has_shortest_path, relations = find_shortest_path(conn_gr, query)

    if has_shortest_path:
        if len(relations) == 3:
            add_to_memory(relations[0], relations[1], relations[2])
            if RULES_REGISTRY[relations[1]]["reverse"] is not None:
                add_to_memory(relations[2], RULES_REGISTRY[relations[1]]["reverse"], relations[0])
            return conn_gr, True, f"{relations}"
        else:
            return conn_gr, False, f'Нет кратчайшего пути {relations}'
    else:
        return conn_gr, False, ""
