# Здесь определяются функции опператоров, которые может вернуть нейропарсер

import networkx as nx
import json
from logical_block import resolve_query, find_all_conn, take_shortcut, RULES_REGISTRY


def add_to_long_context(key: str, conn: str, value: str, filename='context.json') -> None:
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            data = json.load(file)
    except FileNotFoundError:
        data = {"short_context": {}, "long_context": {}}
    except json.JSONDecodeError:
        data = {"short_context": {}, "long_context": {}}

    # Убедимся, что ключи есть (на случай, если файл был без них)
    data.setdefault("short_context", {})
    data.setdefault("long_context", {})
    data["long_context"].setdefault(key, {})

    data["long_context"][key] = {"connection": conn, "value": value}

    with open(filename, 'w', encoding='utf-8') as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def add_to_short_context(user_query: str, answer: str, filename='context.json') -> None:
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            data = json.load(file)
    except FileNotFoundError:
        data = {"short_context": {}, "long_context": {}}
    except json.JSONDecodeError:
        data = {"short_context": {}, "long_context": {}}

    if len(data["short_context"]) >= 20:
        # Удаляем самый старый элемент (первый добавленный)
        oldest_key = next(iter(data["short_context"]), None)
        if oldest_key:
            del data["short_context"][oldest_key]

    data.setdefault("short_context", {})
    data.setdefault("long_context", {})
    data["short_context"].setdefault(user_query, {})

    data["short_context"][user_query] = {"answer": answer}

    with open(filename, 'w', encoding='utf-8') as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

def search_query(query: list) -> str:
    try:
        conn_gr = nx.DiGraph()
        conn_gr, has_shortest_path, relation = resolve_query(conn_gr, query)

        if has_shortest_path:
            add_to_short_context(" ".join(query), relation)
            return relation
        else:
            reversed_gr = nx.reverse(conn_gr, copy=True)

            for _, __, data in reversed_gr.edges(data=True):
                data["relation"] = RULES_REGISTRY[data["relation"]]["reverse"]

            conn_gr = nx.DiGraph()
            query[1], query[2] = query[2], query[1]

            conn_gr, has_shortest_path, relation = resolve_query(conn_gr, query)

            if has_shortest_path:
                query[1], query[2] = query[2], query[1]
                add_to_short_context(" ".join(query), relation)
                return relation
            else:
                full_gr = nx.compose(conn_gr, reversed_gr)

                conn_gr, has_shortest_path, relation = resolve_query(full_gr, query)

                if has_shortest_path:
                    query[1], query[2] = query[2], query[1]
                    add_to_short_context(" ".join(query), relation)
                    return relation
                else:
                    return 'Нет пути'
                
    except FileNotFoundError:
        return "Ошибка: Файл memory.json не найден!"
    except json.JSONDecodeError:
        return "Ошибка: Файл поврежден и не является валидным JSON!"
    except Exception as e:
        return f"Произошла ошибка: {str(e)}"


def path_query(query: list) -> str:
    try:
        conn_gr = nx.DiGraph()
        find_all_conn(query[1], conn_gr, set())

        # Этап 1: прямой поиск
        if conn_gr.has_node(query[2]) and nx.has_path(conn_gr, query[1], query[2]):
            graph = conn_gr

        else:
            reversed_gr = nx.reverse(conn_gr, copy=True)

            for _, __, data in reversed_gr.edges(data=True):
                data["relation"] = RULES_REGISTRY[data["relation"]]["reverse"]

            # Этап 2: обратный поиск
            conn_gr = nx.DiGraph()
            query[1], query[2] = query[2], query[1]

            find_all_conn(query[1], conn_gr, set())

            if conn_gr.has_node(query[2]) and nx.has_path(conn_gr, query[1], query[2]):
                graph = conn_gr

            else:
                # Этап 3: объединение графов
                full_gr = nx.compose(conn_gr, reversed_gr)

                if full_gr.has_node(query[2]) and nx.has_path(full_gr, query[1], query[2]):
                    graph = full_gr
                else:
                    query[1], query[2] = query[2], query[1]
                    return "Нет пути"

        path = nx.shortest_path(
            graph,
            source=query[1],
            target=query[2]
        )

        print(f"Найден путь: {path}")

        relations = take_shortcut(graph, path)
        print(relations)

        add_to_short_context(" ".join(query), str(relations))

        query[1], query[2] = query[2], query[1]
        return str(relations)

    except FileNotFoundError:
        return "Ошибка: Файл memory.json не найден!"
    except json.JSONDecodeError:
        return "Ошибка: Файл поврежден и не является валидным JSON!"
    except Exception as e:
        return f"Произошла ошибка: {str(e)}"


def check_query(query: list) -> str:
    try:
        original_query = query.copy()
        op = query[2]
        del query[2]
        
        print(f"Проверка связи: {query[1]} {op} {query[2]}")

        conn_gr = nx.DiGraph()
        conn_gr, has_shortest_path, relation = resolve_query(conn_gr, query)

        if has_shortest_path:
            if len(relation.split()) == 3 and relation.split()[1] == op:
                add_to_short_context(" ".join(original_query), f"Да, {relation}")
                return f"Да, {relation}"
            
            elif len(relation.split()) == 3 and relation.split()[1] != op:
                add_to_short_context(" ".join(original_query), f"Нет, {relation}")
                return f"Нет, {relation}"
            
            else:
                add_to_short_context(" ".join(original_query), f"Не могу проверить, так как найденная связь слишком сложная: {relation}")
                return f"Не могу проверить, так как найденная связь слишком сложная: {relation}"
            
        else:
            reversed_gr = nx.reverse(conn_gr, copy=True)
            
            for _, __, data in reversed_gr.edges(data=True):
                data["relation"] = RULES_REGISTRY[data["relation"]]["reverse"]
            conn_gr = nx.DiGraph()
            query[1], query[2] = query[2], query[1]

            conn_gr, has_shortest_path, relation = resolve_query(conn_gr, query)

            if has_shortest_path:
                query[1], query[2] = query[2], query[1]
                if len(relation.split()) == 3 and relation.split()[1] == op:
                    add_to_short_context(" ".join(original_query), f"Да, {relation}")
                    return f"Да, {relation}"
                
                elif len(relation.split()) == 3 and relation.split()[1] != op:
                    add_to_short_context(" ".join(original_query), f"Нет, {relation}")
                    return f"Нет, {relation}"
                
                else:
                    add_to_short_context(" ".join(original_query), f"Не могу проверить, так как найденная связь слишком сложная: {relation}")
                    return f"Не могу проверить, так как найденная связь слишком сложная: {relation}"
            
            else:
                full_gr = nx.compose(conn_gr, reversed_gr)

                conn_gr, has_shortest_path, relation = resolve_query(full_gr, query)

                query[1], query[2] = query[2], query[1]

                if has_shortest_path:
                    if len(relation.split()) == 3 and relation.split()[1] == op:
                        add_to_short_context(" ".join(original_query), f"Да, {relation}")
                        return f"Да, {relation}"
                    elif len(relation.split()) == 3 and relation.split()[1] != op:
                        add_to_short_context(" ".join(original_query), f"Нет, {relation}")
                        return f"Нет, {relation}"
                    else:
                        add_to_short_context(" ".join(original_query), f"Не могу проверить, так как найденная связь слишком сложная: {relation}")
                        return f"Не могу проверить, так как найденная связь слишком сложная: {relation}"
                else:
                    add_to_short_context(" ".join(original_query), "Не могу проверить, так как связь не найдена")
                    return "Не могу проверить, так как связь не найдена"
                
    except FileNotFoundError:
        return "Ошибка: Файл memory.json не найден!"
    except json.JSONDecodeError:
        return "Ошибка: Файл поврежден и не является валидным JSON!"
    except Exception as e:
        return f"Произошла ошибка: {str(e)}"


def remember_query(query: list) -> str:
    try:
        add_to_long_context(query[1], query[2], query[3])
        add_to_short_context(" ".join(query), f"Запомнил: {query[1]} {query[2]} {query[3]}") 
        return f"Запомнил: {query[1]} {query[2]} {query[3]}"
    except FileNotFoundError:
        return "Ошибка: Файл context.json не найден!"
    except json.JSONDecodeError:
        return "Ошибка: Файл поврежден и не является валидным JSON!"
    except Exception as e:
        return f"Произошла ошибка: {str(e)}"


def definition_query(query: list) -> str:
    try:
        conn_gr = nx.DiGraph()
        conn_gr, has_shortest_path, relation = resolve_query(conn_gr, query)

        if has_shortest_path:
            add_to_short_context(" ".join(query), relation)
            return relation
        else:
            return 'Нет определения'
    except FileNotFoundError:
        return "Ошибка: Файл memory.json не найден!"
    except json.JSONDecodeError:
        return "Ошибка: Файл поврежден и не является валидным JSON!"
    except Exception as e:
        return f"Произошла ошибка: {str(e)}"