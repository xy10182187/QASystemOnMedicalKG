from types import MappingProxyType


EXAMPLES = (
    MappingProxyType({
        "id": "Disease:糖尿病",
        "name": "糖尿病",
        "type": "Disease",
        "typeLabel": "疾病",
        "questions": (
            "糖尿病有哪些症状？",
            "糖尿病需要做什么检查？",
            "糖尿病饮食上需要注意什么？",
        ),
    }),
    MappingProxyType({
        "id": "Disease:高血压",
        "name": "高血压",
        "type": "Disease",
        "typeLabel": "疾病",
        "questions": (
            "高血压的易感人群有哪些？",
            "高血压怎么治疗？",
            "高血压常用药品有哪些？",
        ),
    }),
    MappingProxyType({
        "id": "Disease:乳腺癌",
        "name": "乳腺癌",
        "type": "Disease",
        "typeLabel": "疾病",
        "questions": (
            "乳腺癌有哪些症状？",
            "乳腺癌需要做什么检查？",
            "乳腺癌有哪些并发疾病？",
        ),
    }),
)

DEFAULT_SUGGESTED_QUESTIONS = EXAMPLES[0]["questions"]


def examples_response():
    return [
        {
            "id": item["id"],
            "name": item["name"],
            "type": item["type"],
            "typeLabel": item["typeLabel"],
            "questions": list(item["questions"]),
        }
        for item in EXAMPLES
    ]