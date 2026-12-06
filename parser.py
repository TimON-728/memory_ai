import json
import networkx as nx
from logical_block import resolve_query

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