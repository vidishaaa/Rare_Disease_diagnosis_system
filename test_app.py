"""
Test script to verify the application components work correctly.
"""

import sys
import os

def test_imports():
    """Test if all required modules can be imported."""
    print("Testing imports...")
    try:
        import pandas as pd
        print("✅ pandas imported successfully")
        
        import numpy as np
        print("✅ numpy imported successfully")
        
        import streamlit as st
        print("✅ streamlit imported successfully")
        
        from xml_preprocessor import OrphadataPreprocessor
        print("✅ xml_preprocessor imported successfully")
        
        from symptom_matcher import SymptomMatcher
        print("✅ symptom_matcher imported successfully")
        
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_data_files():
    """Test if required data files exist."""
    print("\nTesting data files...")
    
    files_to_check = [
        "en_product4.xml",
        "disease_hpo_mappings.csv"
    ]
    
    all_exist = True
    for file in files_to_check:
        if os.path.exists(file):
            print(f"✅ {file} exists")
        else:
            print(f"❌ {file} missing")
            all_exist = False
    
    return all_exist

def test_preprocessor():
    """Test the XML preprocessor."""
    print("\nTesting XML preprocessor...")
    try:
        from xml_preprocessor import OrphadataPreprocessor
        preprocessor = OrphadataPreprocessor("en_product4.xml")
        print("✅ Preprocessor initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Preprocessor error: {e}")
        return False

def test_symptom_matcher():
    """Test the symptom matcher."""
    print("\nTesting symptom matcher...")
    try:
        from symptom_matcher import SymptomMatcher
        matcher = SymptomMatcher("disease_hpo_mappings.csv")
        matcher.load_mappings()
        print("✅ Symptom matcher loaded successfully")
        
        # Test with sample symptoms
        test_symptoms = "intellectual disability, seizures"
        candidates = matcher.analyze_symptoms(test_symptoms, top_k=3)
        print(f"✅ Found {len(candidates)} candidate diseases")
        return True
    except Exception as e:
        print(f"❌ Symptom matcher error: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 Testing Rare Disease Diagnosis Support System")
    print("=" * 50)
    
    tests = [
        ("Imports", test_imports),
        ("Data Files", test_data_files),
        ("Preprocessor", test_preprocessor),
        ("Symptom Matcher", test_symptom_matcher)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n--- {test_name} ---")
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} test failed")
    
    print(f"\n{'=' * 50}")
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! The system is ready to use.")
        print("\nTo run the Streamlit app:")
        print("streamlit run app.py")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
