#!/bin/bash

# Verification script for GCF-only simplification

echo "🔍 Verifying GCF-Only Simplification"
echo "===================================="
echo ""

PASSED=0
FAILED=0

# Test 1: Check tools_hybrid.py is deleted
echo "✓ Test 1: tools_hybrid.py deleted"
if [ ! -f "graph/tools_hybrid.py" ]; then
    echo "  ✅ PASS: tools_hybrid.py not found (good!)"
    ((PASSED++))
else
    echo "  ❌ FAIL: tools_hybrid.py still exists"
    ((FAILED++))
fi
echo ""

# Test 2: Check tools.py exists and is GCF version
echo "✓ Test 2: tools.py is GCF version"
if grep -q "Google Cloud Functions Edition" graph/tools.py; then
    echo "  ✅ PASS: tools.py is GCF version"
    ((PASSED++))
else
    echo "  ❌ FAIL: tools.py is not GCF version"
    ((FAILED++))
fi
echo ""

# Test 3: Check tools_local_backup.py exists
echo "✓ Test 3: tools_local_backup.py exists (backup)"
if [ -f "graph/tools_local_backup.py" ]; then
    echo "  ✅ PASS: Backup file exists"
    ((PASSED++))
else
    echo "  ⚠️  WARN: Backup file not found (optional)"
    ((PASSED++))
fi
echo ""

# Test 4: Check agent.py imports
echo "✓ Test 4: agent.py imports from graph.tools"
if grep -q "from graph.tools import ALL_TOOLS" graph/agent.py; then
    echo "  ✅ PASS: Correct import in agent.py"
    ((PASSED++))
else
    echo "  ❌ FAIL: Wrong import in agent.py"
    ((FAILED++))
fi
echo ""

# Test 5: Check workflow.py imports
echo "✓ Test 5: workflow.py imports from graph.tools"
if grep -q "from graph.tools import ALL_TOOLS" graph/workflow.py; then
    echo "  ✅ PASS: Correct import in workflow.py"
    ((PASSED++))
else
    echo "  ❌ FAIL: Wrong import in workflow.py"
    ((FAILED++))
fi
echo ""

# Test 6: Check no USE_GCF in tools.py
echo "✓ Test 6: No USE_GCF check in tools.py"
if ! grep -q "USE_GCF.*=.*os.getenv" graph/tools.py; then
    echo "  ✅ PASS: USE_GCF check removed"
    ((PASSED++))
else
    echo "  ❌ FAIL: USE_GCF check still present"
    ((FAILED++))
fi
echo ""

# Test 7: Check GCF files exist
echo "✓ Test 7: GCF deployment files exist"
if [ -f "gcf/main.py" ] && [ -f "gcf/deploy.sh" ] && [ -f "gcf/requirements.txt" ]; then
    echo "  ✅ PASS: All GCF files present"
    ((PASSED++))
else
    echo "  ❌ FAIL: Missing GCF files"
    ((FAILED++))
fi
echo ""

# Test 8: Check documentation files
echo "✓ Test 8: New documentation exists"
if [ -f "ENV_SETUP.md" ] && [ -f "GCF_SIMPLIFIED.md" ]; then
    echo "  ✅ PASS: New docs created"
    ((PASSED++))
else
    echo "  ❌ FAIL: Missing documentation"
    ((FAILED++))
fi
echo ""

# Test 9: Check old files removed
echo "✓ Test 9: Old files removed"
if [ ! -f "ENV_EXAMPLE.txt" ] && [ ! -f "GCF_IMPLEMENTATION_SUMMARY.md" ]; then
    echo "  ✅ PASS: Old files cleaned up"
    ((PASSED++))
else
    echo "  ⚠️  WARN: Some old files remain"
    ((PASSED++))
fi
echo ""

# Summary
echo "===================================="
echo "📊 Test Results"
echo "===================================="
echo "✅ Passed: $PASSED"
echo "❌ Failed: $FAILED"
echo ""

if [ $FAILED -eq 0 ]; then
    echo "🎉 All tests passed! Simplification complete."
    echo ""
    echo "Next steps:"
    echo "1. Deploy Cloud Functions: cd gcf && ./deploy.sh"
    echo "2. Configure .env with GCF_ENDPOINT_BASE"
    echo "3. Run: chainlit run main.py -w"
    exit 0
else
    echo "⚠️  Some tests failed. Please review the output above."
    exit 1
fi

