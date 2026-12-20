from parser import translate_to_macnine, translate_to_people
from main import main

for _ in range(10):
    # ? — вопросы о связи (разные формулировки)
    print(translate_to_macnine("Как связаны Лондон и Англия?"))
    print(translate_to_macnine("Что общего у кошки и собаки?"))
    print(translate_to_macnine("Расскажи, как связаны Солнце и Луна"))
    print(translate_to_macnine("Есть ли связь между водой и льдом?"))

    # ?= — проверка связи (факты, числа, утверждения)
    print(translate_to_macnine("Правда ли, что 5 больше 2?"))
    print(translate_to_macnine("Верно ли, что Байкал — озеро?"))
    print(translate_to_macnine("Является ли Python языком программирования?"))
    print(translate_to_macnine("Москва — это столица России?"))

    # ! — показ пути (цепочки)
    print(translate_to_macnine("Покажи цепочку от атома до молекулы"))
    print(translate_to_macnine("Как ты понял, что Москва в Евразии?"))
    print(translate_to_macnine("Как связаны Рим и Италия? А как ты понял?"))
    print(translate_to_macnine("Объясни путь от клетки до организма"))

    # = — запоминание фактов
    print(translate_to_macnine("Запомни, что Париж — столица Франции"))
    print(translate_to_macnine("Мой любимый цвет — синий"))
    print(translate_to_macnine("Кофе содержит кофеин"))
    print(translate_to_macnine("Запомни, Ломоносов — мой кумир"))

    # НЕТ — только парочка для проверки, что не всё подряд переводит
    print(translate_to_macnine("Привет, как настроение?"))
    print(translate_to_macnine("Сколько будет 123 умножить на 45?"))
    print(translate_to_macnine("Какая завтра погода?"))
    print(translate_to_macnine("Расскажи анекдот"))

    # Сложные запросы
    print(translate_to_macnine("Привет, как дела? Короче, у меня вопрос. Электрон - это же не частица и не волна? Тогда два электрона могут войти в резонанс, разве нет?"))
    print(translate_to_macnine("Привет! Как связаны дерево и бумага? И что общего у кошки и собаки?"))
    print(translate_to_macnine("Правда ли, что 5 больше 2? Покажи путь от Москвы до Евразии. И как дела?"))
    print(translate_to_macnine("Запомни, что Париж — столица Франции. Верно ли, что Байкал — озеро? А как связаны Рим и Италия?"))
    print(translate_to_macnine("Электрон — это частица или волна? И может ли электрон вступить в резонанс?"))
    print(translate_to_macnine("Как связаны Лондон и Англия? А как ты понял? И ещё: правда ли, что 1 меньше 3?"))

    print("-" * 40)


for _ in range(10):
    print(translate_to_people("Как связаны 5 и 2?","[5 > 2]"))
    print(translate_to_people("Как связаны Байкал и озеро?","[Байкал is_a озеро]"))
    print(translate_to_people("Как связаны Python и язык_программирования?","[Python is_a язык_программирования]"))
    print(translate_to_people("Как связаны Москва и столица_россии?","[Москва is_a столица_россии]"))
    print(translate_to_people("Как связаны атом и молекула?","[атом is_a молекула, молекула part_of клетка]"))
    print(translate_to_people("Как связаны любимый_цвет и синий?","[любимый_цвет is_a синий]"))
    print(translate_to_people("Как связаны кофеин и кофе, кофе и напиток, напиток и еда, еда и жизнь?","[кофеин part_of кофе, кофе part_of напиток, напиток part_of еда, еда part_of жизнь]"))
    print(translate_to_people("Как связаны Ломоносов и кумир, кумир и вдохновение, вдохновение и творчество?","[Ломоносов is_a кумир, кумир part_of вдохновение, вдохновение part_of творчество]"))