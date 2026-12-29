def test_cors_allows_only_the_local_front_end(client):
    allowed = client.get("/health", headers={"Origin": "http://localhost:8501"})
    blocked = client.get("/health", headers={"Origin": "http://evil.example"})
    header = "access-control-allow-origin"
    assert allowed.headers[header] == "http://localhost:8501"
    assert header not in blocked.headers


def test_documentation_is_complete(client):
    spec = client.get("/openapi.json").json()
    assert spec["info"]["version"] == "1.0.0"
    described_tags = {tag["name"] for tag in spec["tags"] if tag["description"]}
    for methods in spec["paths"].values():
        for endpoint in methods.values():
            assert endpoint["summary"]
            assert endpoint["description"]  # taken from the docstring
            assert set(endpoint["tags"]) <= described_tags
    assert client.get("/docs").status_code == 200
