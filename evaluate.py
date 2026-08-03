from rag import ask

# Fill in with real Q/A pairs from your test PDF
TEST_SET = [
    {"question": "What is the starting annual base salary?", "expected_contains": "90000"},
    {"question": "What is the RSU value?", "expected_contains": "28800"},
    {"question": "Who is the employer signee?", "expected_contains": "Taylor Stroud"},
]

def run_eval():
    correct = 0
    for case in TEST_SET:
        result = ask(case["question"])
        hit = case["expected_contains"].lower() in result["answer"].lower()
        correct += hit
        print(f"[{'PASS' if hit else 'FAIL'}] {case['question']}")
        print(f"   -> {result['answer'][:150]}")
    print(f"\nScore: {correct}/{len(TEST_SET)}")

if __name__ == "__main__":
    run_eval()
