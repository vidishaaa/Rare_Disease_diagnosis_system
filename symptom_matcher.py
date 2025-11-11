"""
Symptom Matching Algorithm for Rare Disease Diagnosis Support
Computes overlap between patient symptoms and disease HPO terms.
"""

import pandas as pd
import re
from typing import List, Dict, Tuple, Set
from collections import defaultdict
import numpy as np

class SymptomMatcher:
    """
    Matches patient symptoms with disease HPO terms to find potential diagnoses.
    """
    
    def __init__(self, mappings_file: str):
        """
        Initialize the symptom matcher with disease-HPO mappings.
        
        Args:
            mappings_file (str): Path to CSV file with disease-HPO mappings
        """
        self.mappings_file = mappings_file
        self.df = None
        self.disease_hpo_map = None
        self.hpo_disease_map = None
        
    def load_mappings(self) -> None:
        """Load disease-HPO mappings from CSV file."""
        print("Loading disease-HPO mappings...")
        self.df = pd.read_csv(self.mappings_file)
        print(f"Loaded {len(self.df)} mappings for {self.df['orpha_code'].nunique()} diseases")
        
        # Create disease -> HPO terms mapping
        self.disease_hpo_map = defaultdict(set)
        for _, row in self.df.iterrows():
            orpha_code = row['orpha_code']
            hpo_label = row['hpo_label'].lower().strip()
            self.disease_hpo_map[orpha_code].add(hpo_label)
            
        # Create HPO -> diseases mapping for faster lookup
        self.hpo_disease_map = defaultdict(set)
        for _, row in self.df.iterrows():
            hpo_label = row['hpo_label'].lower().strip()
            orpha_code = row['orpha_code']
            self.hpo_disease_map[hpo_label].add(orpha_code)
            
        print(f"Created mappings for {len(self.disease_hpo_map)} diseases and {len(self.hpo_disease_map)} HPO terms")
    
    def normalize_symptom(self, symptom: str) -> str:
        """
        Normalize symptom text for better matching.
        
        Args:
            symptom (str): Raw symptom text
            
        Returns:
            str: Normalized symptom text
        """
        # Convert to lowercase and strip whitespace
        normalized = symptom.lower().strip()
        
        # Remove common medical prefixes/suffixes that might vary
        normalized = re.sub(r'\b(severe|mild|moderate|progressive|chronic|acute)\b', '', normalized)
        normalized = re.sub(r'\b(syndrome|disorder|disease|condition)\b', '', normalized)
        
        # Remove extra whitespace
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        
        return normalized
    
    def extract_symptoms_from_text(self, text: str) -> List[str]:
        """
        Extract individual symptoms from text input.
        
        Args:
            text (str): Text containing symptoms (comma-separated or newline-separated)
            
        Returns:
            List[str]: List of normalized symptoms
        """
        # Split by common delimiters
        symptoms = re.split(r'[,;\n\r]+', text)
        
        # Normalize each symptom
        normalized_symptoms = []
        for symptom in symptoms:
            normalized = self.normalize_symptom(symptom)
            if normalized and len(normalized) > 2:  # Filter out very short terms
                normalized_symptoms.append(normalized)
                
        return normalized_symptoms
    
    def find_exact_matches(self, symptoms: List[str]) -> Dict[str, Set[str]]:
        """
        Find diseases with exact HPO term matches.
        
        Args:
            symptoms (List[str]): List of normalized symptoms
            
        Returns:
            Dict[str, Set[str]]: Dictionary mapping disease codes to matched HPO terms
        """
        exact_matches = defaultdict(set)
        
        for symptom in symptoms:
            if symptom in self.hpo_disease_map:
                diseases = self.hpo_disease_map[symptom]
                for disease in diseases:
                    exact_matches[disease].add(symptom)
                    
        return exact_matches
    
    def find_partial_matches(self, symptoms: List[str], threshold: float = 0.7) -> Dict[str, Set[str]]:
        """
        Find diseases with partial HPO term matches using fuzzy matching.
        
        Args:
            symptoms (List[str]): List of normalized symptoms
            threshold (float): Similarity threshold for partial matches
            
        Returns:
            Dict[str, Set[str]]: Dictionary mapping disease codes to matched HPO terms
        """
        partial_matches = defaultdict(set)
        
        for symptom in symptoms:
            for hpo_term, diseases in self.hpo_disease_map.items():
                # Calculate simple similarity based on word overlap
                similarity = self._calculate_similarity(symptom, hpo_term)
                if similarity >= threshold:
                    for disease in diseases:
                        partial_matches[disease].add(f"{hpo_term} (similarity: {similarity:.2f})")
                        
        return partial_matches
    
    def _calculate_similarity(self, symptom: str, hpo_term: str) -> float:
        """
        Calculate similarity between symptom and HPO term.
        
        Args:
            symptom (str): Patient symptom
            hpo_term (str): HPO term
            
        Returns:
            float: Similarity score between 0 and 1
        """
        # Split into words
        symptom_words = set(symptom.split())
        hpo_words = set(hpo_term.split())
        
        if not symptom_words or not hpo_words:
            return 0.0
            
        # Calculate Jaccard similarity
        intersection = len(symptom_words.intersection(hpo_words))
        union = len(symptom_words.union(hpo_words))
        
        if union == 0:
            return 0.0
            
        jaccard_similarity = intersection / union
        
        # Boost score if one term is contained in the other
        if symptom in hpo_term or hpo_term in symptom:
            jaccard_similarity = max(jaccard_similarity, 0.8)
            
        return jaccard_similarity
    
    def calculate_overlap_score(self, disease_code: str, matched_symptoms: Set[str]) -> float:
        """
        Calculate overlap score for a disease based on matched symptoms.
        
        Args:
            disease_code (str): Disease Orpha code
            matched_symptoms (Set[str]): Set of matched symptoms
            
        Returns:
            float: Overlap score between 0 and 1
        """
        if disease_code not in self.disease_hpo_map:
            return 0.0
            
        total_hpo_terms = len(self.disease_hpo_map[disease_code])
        matched_count = len(matched_symptoms)
        
        if total_hpo_terms == 0:
            return 0.0
            
        # Calculate overlap ratio
        overlap_ratio = matched_count / total_hpo_terms
        
        # Apply confidence scaling based on number of matches
        confidence_factor = min(1.0, matched_count / 5.0)  # Cap at 5 matches
        
        return overlap_ratio * confidence_factor
    
    def find_candidate_diseases(self, symptoms: List[str], top_k: int = 5) -> List[Dict]:
        """
        Find top candidate diseases based on symptom overlap.
        
        Args:
            symptoms (List[str]): List of patient symptoms
            top_k (int): Number of top candidates to return
            
        Returns:
            List[Dict]: List of candidate diseases with scores and matched symptoms
        """
        if self.df is None:
            raise ValueError("Mappings not loaded. Call load_mappings() first.")
            
        print(f"Analyzing {len(symptoms)} symptoms...")
        
        # Find exact matches
        exact_matches = self.find_exact_matches(symptoms)
        print(f"Found exact matches for {len(exact_matches)} diseases")
        
        # Find partial matches
        partial_matches = self.find_partial_matches(symptoms)
        print(f"Found partial matches for {len(partial_matches)} diseases")
        
        # Combine matches
        all_matches = defaultdict(set)
        for disease, symptoms_set in exact_matches.items():
            all_matches[disease].update(symptoms_set)
        for disease, symptoms_set in partial_matches.items():
            all_matches[disease].update(symptoms_set)
        
        # Calculate scores and create candidates
        candidates = []
        for disease_code, matched_symptoms in all_matches.items():
            if not matched_symptoms:
                continue
                
            # Get disease information
            disease_info = self.df[self.df['orpha_code'] == disease_code].iloc[0]
            disease_name = disease_info['disease_name']
            
            # Calculate overlap score
            overlap_score = self.calculate_overlap_score(disease_code, matched_symptoms)
            
            # Calculate confidence score (combination of overlap and match count)
            match_count = len(matched_symptoms)
            confidence_score = min(1.0, overlap_score * (1 + 0.1 * match_count))
            
            candidate = {
                'orpha_code': disease_code,
                'disease_name': disease_name,
                'matched_symptoms': list(matched_symptoms),
                'overlap_score': overlap_score,
                'confidence_score': confidence_score,
                'match_count': match_count,
                'total_hpo_terms': len(self.disease_hpo_map.get(disease_code, set()))
            }
            candidates.append(candidate)
        
        # Sort by confidence score and return top k
        candidates.sort(key=lambda x: x['confidence_score'], reverse=True)
        return candidates[:top_k]
    
    def analyze_symptoms(self, symptom_text: str, top_k: int = 5) -> List[Dict]:
        """
        Complete symptom analysis pipeline.
        
        Args:
            symptom_text (str): Text containing patient symptoms
            top_k (int): Number of top candidates to return
            
        Returns:
            List[Dict]: List of top candidate diseases
        """
        # Extract and normalize symptoms
        symptoms = self.extract_symptoms_from_text(symptom_text)
        print(f"Extracted symptoms: {symptoms}")
        
        if not symptoms:
            return []
            
        # Find candidate diseases
        candidates = self.find_candidate_diseases(symptoms, top_k)
        
        return candidates

def main():
    """Main function for testing the symptom matcher."""
    matcher = SymptomMatcher("disease_hpo_mappings.csv")
    matcher.load_mappings()
    
    # Test with sample symptoms
    test_symptoms = """
    intellectual disability, seizures, spasticity, macrocephaly
    """
    
    candidates = matcher.analyze_symptoms(test_symptoms)
    
    print(f"\nTop {len(candidates)} candidate diseases:")
    for i, candidate in enumerate(candidates, 1):
        print(f"\n{i}. {candidate['disease_name']} (Orpha: {candidate['orpha_code']})")
        print(f"   Confidence: {candidate['confidence_score']:.3f}")
        print(f"   Matched symptoms: {', '.join(candidate['matched_symptoms'][:3])}...")
        print(f"   Total HPO terms: {candidate['total_hpo_terms']}")

if __name__ == "__main__":
    main()

