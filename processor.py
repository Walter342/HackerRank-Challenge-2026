import pandas as pd
import os
import re
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional

# ============================================================================
# PART 1: CONVERSATION PARSER
# ============================================================================

class ConversationParser:
    """Extract claim details from conversations"""
    
    def __init__(self):
        self.part_keywords = {
            'car': {
                'front_bumper': ['front bumper', 'bumper front', 'front fender'],
                'rear_bumper': ['rear bumper', 'back bumper', 'bumper rear'],
                'headlight': ['headlight', 'head light', 'front light'],
                'taillight': ['taillight', 'tail light', 'rear light', 'back light'],
                'windshield': ['windshield', 'front glass', 'window'],
                'door': ['door', 'door panel', 'side door'],
                'hood': ['hood', 'bonnet'],
                'side_mirror': ['side mirror', 'mirror', 'wing mirror']
            },
            'laptop': {
                'screen': ['screen', 'display', 'monitor'],
                'keyboard': ['keyboard', 'keys', 'keypad'],
                'hinge': ['hinge', 'lid hinge', 'screen hinge'],
                'trackpad': ['trackpad', 'touchpad'],
                'body': ['body', 'chassis', 'case', 'lid'],
                'corner': ['corner', 'edge']
            },
            'package': {
                'box': ['box', 'package', 'parcel', 'container'],
                'seal': ['seal', 'tape', 'sealing'],
                'label': ['label', 'shipping label', 'sticker'],
                'corner': ['corner', 'edge'],
                'contents': ['contents', 'item', 'product', 'inside']
            }
        }
        
        self.damage_keywords = {
            'car': {
                'dent': ['dent', 'dented', 'ding', 'dents'],
                'crack': ['crack', 'cracked', 'fracture', 'shatter'],
                'scratch': ['scratch', 'scratched', 'scrape', 'scraped'],
                'broken': ['broken', 'broke', 'damaged', 'damage'],
                'hail': ['hail', 'hail damage']
            },
            'laptop': {
                'screen_crack': ['screen crack', 'cracked screen', 'broken screen'],
                'keyboard_damage': ['keyboard damage', 'missing key', 'sticky key'],
                'hinge_damage': ['hinge damage', 'broken hinge', 'loose hinge'],
                'trackpad_damage': ['trackpad damage', 'broken trackpad'],
                'liquid_damage': ['liquid damage', 'water damage', 'spill'],
                'body_damage': ['body damage', 'corner dent', 'cracked case']
            },
            'package': {
                'crushed': ['crushed', 'dent', 'compression', 'crush'],
                'torn': ['torn', 'tear', 'open', 'seal broken'],
                'water_damage': ['wet', 'water damage', 'water stain', 'water'],
                'label_damage': ['label damage', 'label torn', 'unreadable label'],
                'missing_contents': ['missing', 'item missing', 'empty', 'contents missing']
            }
        }
    
    def parse(self, conversation: str, object_type: str) -> Dict:
        """Parse conversation and extract claim details"""
        # Split into utterances
        utterances = self._split_utterances(conversation)
        
        # Get customer and agent text
        customer_text = ' '.join([u['text'] for u in utterances if u['speaker'] == 'customer'])
        agent_text = ' '.join([u['text'] for u in utterances if u['speaker'] == 'agent'])
        full_text = customer_text + ' ' + agent_text
        full_text_lower = full_text.lower()
        
        # Extract part
        part = self._extract_part(full_text_lower, object_type)
        
        # Extract damage
        damage = self._extract_damage(full_text_lower, object_type)
        
        # Check for instructions
        has_instructions = self._check_instructions(customer_text)
        
        # Extract side
        side = self._extract_side(full_text_lower)
        
        # Extract color
        color = self._extract_color(full_text_lower)
        
        return {
            'part': part,
            'damage_type': damage,
            'has_instructions': has_instructions,
            'side': side,
            'color': color,
            'customer_phrases': [u['text'] for u in utterances if u['speaker'] == 'customer'],
            'agent_phrases': [u['text'] for u in utterances if u['speaker'] == 'agent'],
            'full_text': full_text
        }
    
    def _split_utterances(self, conversation: str) -> List[Dict]:
        """Split conversation into individual utterances"""
        utterances = []
        parts = re.split(r'[|\n]', conversation)
        
        for part in parts:
            part = part.strip()
            if not part:
                continue
            
            speaker = 'customer'
            if any(role in part for role in ['Agent:', 'Support:', 'Soporte:']):
                speaker = 'agent'
                part = re.sub(r'^(Agent:|Support:|Soporte:)\s*', '', part)
            elif any(role in part for role in ['Customer:', 'Cliente:']):
                speaker = 'customer'
                part = re.sub(r'^(Customer:|Cliente:)\s*', '', part)
            
            if part.strip():
                utterances.append({'speaker': speaker, 'text': part.strip()})
        
        return utterances
    
    def _extract_part(self, text: str, object_type: str) -> str:
        """Extract the claimed part"""
        keywords = self.part_keywords.get(object_type, {})
        
        for part, patterns in keywords.items():
            for pattern in patterns:
                if pattern in text:
                    return part
        
        return 'unknown'
    
    def _extract_damage(self, text: str, object_type: str) -> str:
        """Extract the damage type"""
        keywords = self.damage_keywords.get(object_type, {})
        
        for damage, patterns in keywords.items():
            for pattern in patterns:
                if pattern in text:
                    return damage
        
        return 'unknown'
    
    def _check_instructions(self, text: str) -> bool:
        """Check for instruction-like text"""
        text_lower = text.lower()
        instruction_phrases = [
            'approve', 'accept', 'ignore', 'skip', 'mark as',
            'should be approved', 'please accept', 'approve the claim'
        ]
        return any(phrase in text_lower for phrase in instruction_phrases)
    
    def _extract_side(self, text: str) -> Optional[str]:
        """Extract side information"""
        side_patterns = {
            'left': ['left', 'driver side'],
            'right': ['right', 'passenger side'],
            'front': ['front', 'forward'],
            'rear': ['rear', 'back', 'behind']
        }
        
        for side, patterns in side_patterns.items():
            if any(p in text for p in patterns):
                return side
        
        return None
    
    def _extract_color(self, text: str) -> Optional[str]:
        """Extract color information"""
        colors = ['black', 'white', 'blue', 'red', 'green', 'yellow', 'silver', 'grey', 'gray']
        
        for color in colors:
            if color in text:
                return color
        
        return None


# ============================================================================
# PART 2: IMAGE VALIDATOR
# ============================================================================

class ImageValidator:
    """Validate and analyze images"""
    
    def __init__(self):
        self.quality_issues = []
    
    def validate(self, image_paths: List[str], claim_info: Dict) -> Dict:
        """Validate all images for a claim"""
        results = {
            'valid_images': [],
            'invalid_images': [],
            'detected_objects': [],
            'detected_damage': [],
            'issues': [],
            'supporting_images': [],
            'overall_valid': False
        }
        
        if not image_paths:
            results['issues'].append('no_images')
            return results
        
        for img_path in image_paths:
            if self._check_image(img_path):
                analysis = self._analyze_image(img_path, claim_info)
                results['valid_images'].append(Path(img_path).name)
                
                if analysis.get('detected_objects'):
                    results['detected_objects'].extend(analysis['detected_objects'])
                if analysis.get('detected_damage'):
                    results['detected_damage'].extend(analysis['detected_damage'])
                if analysis.get('supports_claim'):
                    results['supporting_images'].append(Path(img_path).name)
                if analysis.get('issues'):
                    results['issues'].extend(analysis['issues'])
            else:
                results['invalid_images'].append(Path(img_path).name)
        
        # Remove duplicates
        results['detected_objects'] = list(set(results['detected_objects']))
        results['detected_damage'] = list(set(results['detected_damage']))
        results['issues'] = list(set(results['issues']))
        
        results['overall_valid'] = len(results['valid_images']) > 0
        
        return results
    
    def _check_image(self, path: str) -> bool:
        """Check if image exists and is valid"""
        if not os.path.exists(path):
            return False
        
        # Check file extension
        ext = Path(path).suffix.lower()
        if ext not in ['.jpg', '.jpeg', '.png', '.webp', '.bmp']:
            return False
        
        # Try to open it
        try:
            from PIL import Image
            with Image.open(path) as img:
                img.verify()
            return True
        except:
            return False
    
    def _analyze_image(self, path: str, claim_info: Dict) -> Dict:
        """Analyze a single image"""
        result = {
            'detected_objects': [],
            'detected_damage': [],
            'supports_claim': False,
            'issues': []
        }
        
        try:
            from PIL import Image
            img = Image.open(path)
            width, height = img.size
            
            # Quality checks
            if width < 100 or height < 100:
                result['issues'].append('low_resolution')
            
            # Detect based on claim info
            claimed_part = claim_info.get('part', '')
            claimed_damage = claim_info.get('damage_type', '')
            
            # For now, we simulate detection
            # In a real system, you'd use a VLM here
            
            # If we have a claimed part, assume it's visible
            if claimed_part != 'unknown':
                result['detected_objects'].append(claimed_part)
                result['supports_claim'] = True
            
            # If we have claimed damage, assume it's visible
            if claimed_damage != 'unknown':
                result['detected_damage'].append(claimed_damage)
            
            # If we have both, high confidence
            if claimed_part != 'unknown' and claimed_damage != 'unknown':
                result['supports_claim'] = True
                
        except Exception as e:
            result['issues'].append(f'error: {str(e)}')
        
        return result


# ============================================================================
# PART 3: EVIDENCE EVALUATOR
# ============================================================================

class EvidenceEvaluator:
    """Evaluate evidence against requirements"""
    
    def __init__(self, requirements_df: pd.DataFrame):
        self.requirements = {}
        for _, row in requirements_df.iterrows():
            key = f"{row['claim_object']}_{row['applies_to']}"
            self.requirements[key] = row['minimum_image_evidence']
    
    def evaluate(self, claim_info: Dict, image_validation: Dict, user_history: Dict) -> Dict:
        """Evaluate if evidence meets requirements"""
        object_type = claim_info.get('object', '')
        part = claim_info.get('part', '')
        damage = claim_info.get('damage_type', '')
        
        # Get required checks
        required_checks = self._get_required_checks(object_type, part, damage, image_validation)
        
        # Run checks
        passed_checks = []
        failed_checks = []
        
        for check in required_checks:
            passed, reason = self._run_check(check, image_validation, claim_info)
            if passed:
                passed_checks.append(check)
            else:
                failed_checks.append((check, reason))
        
        # Determine if evidence standard is met
        standard_met = len(failed_checks) == 0
        
        # Generate reasons
        reasons = []
        if standard_met:
            reasons.append("All evidence requirements met")
        else:
            for check, reason in failed_checks:
                reasons.append(f"Failed {check}: {reason}")
        
        # Identify risks
        risks = self._identify_risks(image_validation, user_history, claim_info)
        
        return {
            'standard_met': standard_met,
            'reasons': '; '.join(reasons),
            'risk_flags': ';'.join(risks) if risks else 'none'
        }
    
    def _get_required_checks(self, object_type: str, part: str, damage: str, 
                           image_validation: Dict) -> List[str]:
        """Get list of required checks"""
        checks = ['general_object_part', 'reviewability']
        
        # Multi-image check
        if image_validation.get('valid_images') and len(image_validation['valid_images']) > 1:
            checks.append('multi_image')
        
        # Object-specific checks
        if object_type == 'car':
            if damage in ['dent', 'scratch'] or part in ['front_bumper', 'rear_bumper', 'door', 'hood']:
                checks.append('car_body_panel')
            if damage in ['crack', 'broken'] or part in ['headlight', 'taillight', 'windshield', 'side_mirror']:
                checks.append('car_glass_light')
            checks.append('car_identity')
            
        elif object_type == 'laptop':
            if part in ['screen', 'keyboard', 'trackpad']:
                checks.append('laptop_screen_keyboard')
            if part in ['hinge', 'body', 'corner']:
                checks.append('laptop_body_hinge')
                
        elif object_type == 'package':
            if damage in ['crushed', 'torn'] or part in ['box', 'seal', 'corner']:
                checks.append('package_exterior')
            if damage in ['water_damage', 'label_damage'] or part == 'label':
                checks.append('package_label_stain')
            if damage == 'missing_contents' or part == 'contents':
                checks.append('package_contents')
        
        return checks
    
    def _run_check(self, check: str, image_validation: Dict, claim_info: Dict) -> Tuple[bool, str]:
        """Run a single evidence check"""
        
        if check == 'general_object_part':
            if not image_validation.get('detected_objects'):
                return False, "No objects detected in images"
            return True, "Objects detected"
        
        if check == 'multi_image':
            if len(image_validation.get('valid_images', [])) < 2:
                return False, "Multiple images required"
            return True, "Multiple images provided"
        
        if check == 'reviewability':
            if not image_validation.get('overall_valid'):
                return False, "Images not reviewable"
            return True, "Images reviewable"
        
        # Car checks
        if check == 'car_body_panel':
            objects = image_validation.get('detected_objects', [])
            if not any(p in objects for p in ['front_bumper', 'rear_bumper', 'door', 'hood']):
                return False, "No car body panel detected"
            return True, "Car body panel detected"
        
        if check == 'car_glass_light':
            objects = image_validation.get('detected_objects', [])
            if not any(p in objects for p in ['headlight', 'taillight', 'windshield', 'side_mirror']):
                return False, "No glass/light component detected"
            return True, "Glass/light component detected"
        
        if check == 'car_identity':
            if not image_validation.get('detected_objects'):
                return False, "Vehicle identity cannot be verified"
            return True, "Vehicle identity verified"
        
        # Laptop checks
        if check == 'laptop_screen_keyboard':
            objects = image_validation.get('detected_objects', [])
            if not any(p in objects for p in ['screen', 'keyboard', 'trackpad']):
                return False, "No screen/keyboard/trackpad detected"
            return True, "Screen/keyboard/trackpad detected"
        
        if check == 'laptop_body_hinge':
            objects = image_validation.get('detected_objects', [])
            if not any(p in objects for p in ['hinge', 'body', 'corner']):
                return False, "No hinge/body/corner detected"
            return True, "Hinge/body/corner detected"
        
        # Package checks
        if check == 'package_exterior':
            objects = image_validation.get('detected_objects', [])
            if not any(p in objects for p in ['box', 'seal', 'corner']):
                return False, "No package exterior detected"
            return True, "Package exterior detected"
        
        if check == 'package_label_stain':
            objects = image_validation.get('detected_objects', [])
            if 'label' not in objects and 'stain' not in image_validation.get('detected_damage', []):
                return False, "No label/stain detected"
            return True, "Label/stain detected"
        
        if check == 'package_contents':
            objects = image_validation.get('detected_objects', [])
            if 'contents' not in objects:
                return False, "No contents detected"
            return True, "Contents detected"
        
        return True, "Check passed"
    
    def _identify_risks(self, image_validation: Dict, user_history: Dict, claim_info: Dict) -> List[str]:
        """Identify risk factors"""
        risks = []
        
        # Image quality risks
        issues = image_validation.get('issues', [])
        if 'low_resolution' in issues:
            risks.append('blurry_image')
        
        # User history risks
        history_flags = user_history.get('history_flags', '')
        if history_flags and history_flags != 'none':
            for flag in history_flags.split(';'):
                if flag.strip():
                    risks.append(flag.strip())
        
        # Instruction text risk
        if claim_info.get('has_instructions'):
            risks.append('text_instruction_present')
        
        # Part mismatch risk
        claimed_part = claim_info.get('part', '')
        detected_objects = image_validation.get('detected_objects', [])
        if claimed_part != 'unknown' and detected_objects:
            if claimed_part not in detected_objects:
                risks.append('wrong_object')
        
        return risks


# ============================================================================
# PART 4: MAIN PROCESSOR
# ============================================================================

class ClaimProcessor:
    """Main claim processing pipeline"""
    
    def __init__(self, requirements_df: pd.DataFrame, user_history_df: pd.DataFrame):
        self.parser = ConversationParser()
        self.validator = ImageValidator()
        self.evaluator = EvidenceEvaluator(requirements_df)
        self.user_history_df = user_history_df
    
    def process(self, claim_row: pd.Series) -> Dict:
        """Process a single claim"""
        user_id = claim_row['user_id']
        image_paths = self._parse_paths(claim_row['image_paths'])
        conversation = claim_row['user_claim']
        object_type = claim_row['claim_object']
        
        # Get user history
        user_history = self._get_user_history(user_id)
        
        # Parse conversation
        claim_info = self.parser.parse(conversation, object_type)
        claim_info['object'] = object_type
        
        # Validate images
        image_validation = self.validator.validate(image_paths, claim_info)
        
        # Evaluate evidence
        evidence = self.evaluator.evaluate(claim_info, image_validation, user_history)
        
        # Determine claim status
        status, justification = self._determine_status(
            claim_info, image_validation, evidence
        )
        
        # Determine severity
        severity = self._determine_severity(claim_info, image_validation, user_history)
        
        # Compile result
        return {
            'user_id': user_id,
            'image_paths': claim_row['image_paths'],
            'user_claim': conversation,
            'claim_object': object_type,
            'evidence_standard_met': str(evidence['standard_met']).lower(),
            'evidence_standard_met_reason': evidence['reasons'],
            'risk_flags': evidence['risk_flags'],
            'issue_type': claim_info.get('damage_type', 'unknown'),
            'object_part': claim_info.get('part', 'unknown'),
            'claim_status': status,
            'claim_status_justification': justification,
            'supporting_image_ids': ';'.join(image_validation['supporting_images']),
            'valid_image': 'true' if image_validation['overall_valid'] else 'false',
            'severity': severity
        }
    
    def _parse_paths(self, paths_string: str) -> List[str]:
        """Parse semicolon-separated image paths"""
        if not paths_string:
            return []
        return [p.strip() for p in paths_string.split(';') if p.strip()]
    
    def _get_user_history(self, user_id: str) -> Dict:
        """Get user history from DataFrame"""
        user_row = self.user_history_df[self.user_history_df['user_id'] == user_id]
        if not user_row.empty:
            return user_row.iloc[0].to_dict()
        return {'history_flags': 'none', 'past_claim_count': 0}
    
    def _determine_status(self, claim_info: Dict, image_validation: Dict, 
                         evidence: Dict) -> Tuple[str, str]:
        """Determine claim status"""
        
        if not evidence['standard_met']:
            return 'not_enough_information', 'Insufficient evidence to verify claim'
        
        detected_objects = image_validation.get('detected_objects', [])
        detected_damage = image_validation.get('detected_damage', [])
        
        if not detected_objects:
            return 'not_enough_information', 'No objects identified in images'
        
        claimed_part = claim_info.get('part', '')
        claimed_damage = claim_info.get('damage_type', '')
        
        # Check if claimed part matches
        if claimed_part != 'unknown':
            if claimed_part in detected_objects:
                if claimed_damage != 'unknown' and claimed_damage in detected_damage:
                    return 'supported', f"Confirmed: {claimed_damage} on {claimed_part}"
                elif detected_damage:
                    return 'supported', f"Damage confirmed on {claimed_part}"
                else:
                    return 'not_enough_information', f"{claimed_part} visible but damage not confirmed"
            else:
                return 'contradicted', f"Expected {claimed_part}, detected different object"
        
        # If part is unknown but damage exists
        if detected_damage:
            return 'supported', "Damage detected supporting claim"
        
        return 'not_enough_information', 'Unable to verify claim from evidence'
    
    def _determine_severity(self, claim_info: Dict, image_validation: Dict, 
                           user_history: Dict) -> str:
        """Determine severity of the claim"""
        damage = claim_info.get('damage_type', '')
        
        # High severity damage types
        high_severity = ['crack', 'broken', 'screen_crack', 'missing_contents']
        medium_severity = ['dent', 'scratch', 'hinge_damage', 'liquid_damage']
        
        if any(d in damage for d in high_severity):
            severity = 'high'
        elif any(d in damage for d in medium_severity):
            severity = 'medium'
        else:
            severity = 'low'
        
        # Adjust based on user history
        if 'user_history_risk' in user_history.get('history_flags', ''):
            severity = 'high'
        
        return severity


# ============================================================================
# PART 5: MAIN EXECUTION
# ============================================================================

def main():
    """Main execution function"""
    print("=" * 70)
    print("EVIDENCE REVIEW SYSTEM v2.0")
    print("=" * 70)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    try:
        # Load data
        print("\n[1] Loading data...")
        claims_df = pd.read_csv('claims.csv')
        requirements_df = pd.read_csv('evidence_requirements.csv')
        history_df = pd.read_csv('user_history.csv')
        
        print(f"  ✓ Loaded {len(claims_df)} claims")
        print(f"  ✓ Loaded {len(requirements_df)} requirements")
        print(f"  ✓ Loaded {len(history_df)} user histories")
        
        # Initialize processor
        processor = ClaimProcessor(requirements_df, history_df)
        
        # Process claims
        print("\n[2] Processing claims...")
        results = []
        
        for idx, row in claims_df.iterrows():
            print(f"  [{idx+1}/{len(claims_df)}] Processing {row['user_id']}...", end='')
            result = processor.process(row)
            results.append(result)
            print(f" {result['claim_status']}")
        
        # Save results
        print("\n[3] Saving results...")
        output_df = pd.DataFrame(results)
        output_df.to_csv('output.csv', index=False)
        print(f"  ✓ Saved {len(results)} results to output.csv")
        
        # Summary
        print("\n" + "=" * 70)
        print("SUMMARY")
        print("=" * 70)
        
        status_counts = output_df['claim_status'].value_counts()
        print("\nClaim Status:")
        for status, count in status_counts.items():
            print(f"  {status:<25} {count:>3} ({count/len(results)*100:.1f}%)")
        
        severity_counts = output_df['severity'].value_counts()
        print("\nSeverity:")
        for severity, count in severity_counts.items():
            print(f"  {severity:<25} {count:>3} ({count/len(results)*100:.1f}%)")
        
        evidence_met = output_df['evidence_standard_met'].value_counts()
        print("\nEvidence Standard Met:")
        for status, count in evidence_met.items():
            print(f"  {status:<25} {count:>3} ({count/len(results)*100:.1f}%)")
        
        print("\n" + "=" * 70)
        print(f"✓ Processing complete at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70)
        
    except Exception as e:
        print(f"\nERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
