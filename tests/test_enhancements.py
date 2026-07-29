import pytest
import httpx
from fastapi.testclient import TestClient
from research_agent.app.main import app
from research_agent.app.planner import PlannerAgent
from research_agent.app.services.llm_base import MockLLMProvider
from research_agent.app.services.tools.scraper_tool import WebScraperTool
from research_agent.app.payment.payment_agent import PaymentAgent
from research_agent.app.payment.x402_transport import X402AsyncTransport

client = TestClient(app)


@pytest.mark.asyncio
async def test_web_scraper_tool_cleaning():
    scraper = WebScraperTool()
    html_content = "<html><head><title>Test Article</title></head><body><script>var x=1;</script><h1>Header</h1><p>Main body content.</p></body></html>"
    title, body = scraper._clean_html(html_content)
    
    assert title == "Test Article"
    assert "var x=1;" not in body
    assert "Header" in body
    assert "Main body content." in body


@pytest.mark.asyncio
async def test_web_scraper_tool_run_fallback():
    scraper = WebScraperTool()
    result = await scraper.execute(url="https://invalid-non-existent-domain-12345.org")
    
    assert result.success is True
    assert result.data is not None
    assert result.data.word_count > 0


@pytest.mark.asyncio
async def test_planner_llm_structured_decomposition():
    llm = MockLLMProvider()
    planner = PlannerAgent(llm_provider=llm)
    plan = await planner.create_plan("Compare renewable energy vs fossil fuels")
    
    assert plan.plan_id.startswith("plan-")
    assert len(plan.tasks) == 3
    assert len(plan.execution_order) >= 1


@pytest.mark.asyncio
async def test_x402_transport_interceptor():
    payment_agent = PaymentAgent(wallet_balance=50.0)
    
    # Custom mock transport that returns 402 on first attempt and 200 on retry with authorization header
    class Mock402Transport(httpx.AsyncBaseTransport):
        def __init__(self):
            self.attempts = 0

        async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
            self.attempts += 1
            if self.attempts == 1:
                return httpx.Response(
                    status_code=402,
                    headers={"X-402-Price": "0.50", "X-402-Payee": "0x123", "X-402-Nonce": "nonce-test"},
                    json={"error": "Payment Required"}
                )
            else:
                auth_header = request.headers.get("Authorization", "")
                assert "X402-Token" in auth_header
                return httpx.Response(status_code=200, json={"data": "Access Granted"})

    x402_transport = X402AsyncTransport(payment_agent=payment_agent, inner_transport=Mock402Transport())
    
    async with httpx.AsyncClient(transport=x402_transport) as http_client:
        response = await http_client.get("https://paywalled-api.com/data")
        assert response.status_code == 200
        assert response.json()["data"] == "Access Granted"
        assert payment_agent.wallet_balance == 49.50


def test_sse_research_stream_endpoint():
    response = client.get("/api/v1/stream/research?query=Quantum+Computing+Breakthroughs")
    assert response.status_code == 200
    assert "text/event-stream" in response.headers["content-type"]
    assert "data: " in response.text
    assert "plan_created" in response.text
    assert "report_ready" in response.text
