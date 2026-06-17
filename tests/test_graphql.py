
# GraphQL exposes fields in camelCase, so the input keys differ from the REST payload.
def gql_payload(**overrides) -> dict:
    base = {
        "prompt": "Explain a deadlock",
        "modelA": "atlas",
        "responseA": "Two locks each waiting on the other.",
        "modelB": "orion",
        "responseB": "A lock thing.",
    }
    base.update(overrides)
    return base


CREATE = """
mutation Create($input: CreateEvaluationInput!) {
  createEvaluation(input: $input) { id prompt ratings { id } }
}
"""

ADD_RATING = """
mutation Rate($id: Int!, $input: AddRatingInput!) {
  addRating(evaluationId: $id, input: $input) { id ratings { verdict note } }
}
"""

STATS = "query { stats { total rated decided aWinRate counts } }"

GET_ONE = "query Get($id: Int!) { evaluation(id: $id) { id prompt } }"


def gql(client, query, variables=None):
    res = client.post("/graphql", json={"query": query, "variables": variables or {}})
    assert res.status_code == 200
    return res.json()


def test_create_and_query_evaluation(client):
    created = gql(client, CREATE, {"input": gql_payload()})["data"]["createEvaluation"]
    assert created["prompt"] == "Explain a deadlock"

    one = gql(client, GET_ONE, {"id": created["id"]})["data"]["evaluation"]
    assert one["id"] == created["id"]


def test_add_rating_and_stats(client):
    eid = gql(client, CREATE, {"input": gql_payload()})["data"]["createEvaluation"]["id"]

    rated = gql(client, ADD_RATING, {"id": eid, "input": {"verdict": "A", "note": "clearer"}})
    assert rated["data"]["addRating"]["ratings"][0]["verdict"] == "A"

    stats = gql(client, STATS)["data"]["stats"]
    assert stats["counts"]["a"] == 1
    assert stats["aWinRate"] == 1.0


def test_query_missing_evaluation_returns_graphql_error(client):
    body = gql(client, GET_ONE, {"id": 4242})
    assert body["data"] is None
    assert "not found" in body["errors"][0]["message"]
