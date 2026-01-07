"""
Demo script to test AETHER report generation via API.
Tests the complete pipeline with sample topics.
"""
import asyncio
import httpx
import time
from pathlib import Path


BASE_URL = "http://localhost:8000"
SAMPLE_TOPICS = [
    "The Future of Quantum Battery Technology",
    "Neuroplasticity and Learning Enhancement Techniques",
    "Blockchain Applications in Healthcare Systems"
]


async def test_generation(topic: str):
    """Test generating a report for a given topic."""
    print(f"\n{'='*60}")
    print(f"Testing: {topic}")
    print(f"{'='*60}\n")
    
    async with httpx.AsyncClient(timeout=600.0) as client:
        # Step 1: Start generation
        print("[1] Starting generation...")
        response = await client.post(
            f"{BASE_URL}/api/generate",
            json={"topic": topic}
        )
        
        if response.status_code != 200:
            print(f"❌ Error starting generation: {response.status_code}")
            print(response.text)
            return False
        
        data = response.json()
        job_id = data["job_id"]
        print(f"✓ Job created: {job_id}")
        
        # Step 2: Poll for completion
        print("\n[2] Monitoring progress...")
        start_time = time.time()
        
        while True:
            await asyncio.sleep(2)  # Poll every 2 seconds
            
            status_response = await client.get(f"{BASE_URL}/api/status/{job_id}")
            
            if status_response.status_code != 200:
                print(f"❌ Error checking status: {status_response.status_code}")
                return False
            
            status = status_response.json()
            
            # Display progress
            progress = status.get("progress", 0)
            message = status.get("message", "Processing...")
            print(f"   [{progress:3d}%] {message}")
            
            # Check if complete or failed
            if status["status"] == "completed":
                elapsed = time.time() - start_time
                print(f"\n✓ Generation completed in {elapsed:.1f} seconds")
                
                # Download the PDF
                pdf_url = status.get("pdf_url")
                if pdf_url:
                    print(f"\n[3] Downloading PDF from {pdf_url}...")
                    pdf_response = await client.get(f"{BASE_URL}{pdf_url}")
                    
                    if pdf_response.status_code == 200:
                        # Save to outputs directory
                        filename = Path(pdf_url).name
                        output_path = Path("outputs") / f"demo_{filename}"
                        
                        with open(output_path, "wb") as f:
                            f.write(pdf_response.content)
                        
                        print(f"✓ PDF saved to: {output_path}")
                        print(f"   Size: {len(pdf_response.content) / 1024:.1f} KB")
                        return True
                    else:
                        print(f"❌ Error downloading PDF: {pdf_response.status_code}")
                        return False
                else:
                    print("⚠ No PDF URL in response")
                    return False
            
            elif status["status"] == "failed":
                error = status.get("error", "Unknown error")
                print(f"\n❌ Generation failed: {error}")
                return False


async def main():
    """Run demo tests."""
    print("\n" + "="*60)
    print("AETHER v1.0 'Stylus' - Demo Script")
    print("="*60)
    
    # Check if server is running
    print("\n[SETUP] Checking server connection...")
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{BASE_URL}/health")
            if response.status_code == 200:
                health = response.json()
                print(f"✓ Server is healthy: {health.get('system', 'AETHER')}")
            else:
                print("❌ Server health check failed")
                print("Make sure the server is running: python -m uvicorn backend.main:app --reload")
                return
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")
        print("Make sure the server is running: python -m uvicorn backend.main:app --reload")
        return
    
    # Run tests
    print("\n[TESTS] Running generation tests...")
    print(f"Testing {len(SAMPLE_TOPICS)} topics")
    
    results = []
    for topic in SAMPLE_TOPICS:
        success = await test_generation(topic)
        results.append((topic, success))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for topic, success in results:
        status = "✓ PASS" if success else "❌ FAIL"
        print(f"{status}: {topic[:50]}")
    
    success_count = sum(1 for _, s in results if s)
    print(f"\nTotal: {success_count}/{len(results)} successful")
    
    if success_count == len(results):
        print("\n🎉 All tests passed! AETHER is working perfectly.")
    else:
        print("\n⚠ Some tests failed. Check the logs above for details.")


if __name__ == "__main__":
    asyncio.run(main())
