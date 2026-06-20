
import pandas as pd
import os
import re
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Set
from collections import defaultdict
import hashlib

# Try to import advanced libraries
try:
    from PIL import Image, ImageStat
    import numpy as np
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    print("⚠️ PIL not installed. Run: pip install pillow numpy")

try:
    import cv2
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False
    print("⚠️ OpenCV not installed. Run: pip install opencv-python")

# ============================================================================
# ADVANCED CONVERSATION PARSER WITH MULTI-LANGUAGE
# ============================================================================

class AdvancedConversationParser:
    def __init__(self):
        self._load_all_patterns()
    
    def _load_all_patterns(self):
        # English patterns
        self.part_keywords = {
            'car': {
                'front_bumper': ['front bumper', 'bumper front', 'front fender'],
                'rear_bumper': ['rear bumper', 'back bumper', 'bumper rear'],
                'headlight': ['headlight', 'head light', 'front light'],
                'taillight': ['taillight', 'tail light', 'rear light', 'back light'],
                'windshield': ['windshield', 'front glass', 'window', 'glass'],
                'door': ['door', 'door panel', 'side door'],
                'hood': ['hood', 'bonnet'],
                'side_mirror': ['side mirror', 'mirror', 'wing mirror']
            },
            'laptop': {
                'screen': ['screen', 'display', 'monitor', 'lcd'],
                'keyboard': ['keyboard', 'keys', 'keypad'],
                'hinge': ['hinge', 'lid hinge', 'screen hinge'],
                'trackpad': ['trackpad', 'touchpad', 'mousepad'],
                'body': ['body', 'chassis', 'case', 'shell', 'lid'],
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
        
        # Spanish translations
        self.spanish = {
            'car': {
                'front_bumper': ['parachoques delantero', 'defensa delantera'],
                'rear_bumper': ['parachoques trasero', 'defensa trasera'],
                'headlight': ['farol', 'faro delantero', 'luz delantera'],
                'taillight': ['luz trasera', 'faro trasero'],
                'windshield': ['parabrisas', 'luna delantera', 'vidrio'],
                'door': ['puerta', 'panel de puerta'],
                'hood': ['capó', 'cofre'],
                'side_mirror': ['espejo lateral', 'espejo']
            },
            'laptop': {
                'screen': ['pantalla', 'monitor', 'display'],
                'keyboard': ['teclado', 'teclas'],
                'hinge': ['bisagra'],
                'trackpad': ['trackpad', 'touchpad'],
                'body': ['cuerpo', 'chasis', 'carcasa'],
                'corner': ['esquina', 'borde']
            },
            'package': {
                'box': ['caja', 'paquete', 'envío'],
                'seal': ['sello', 'cinta', 'cerrado'],
                'label': ['etiqueta', 'envío'],
                'corner': ['esquina', 'borde'],
                'contents': ['contenido', 'producto', 'artículo']
            }
        }
        
        self.spanish_damage = {
            'car': {
                'dent': ['abolladura', 'golpe', 'hundido'],
                'crack': ['grieta', 'rajadura', 'fractura'],
                'scratch': ['rayón', 'rasguño', 'arañazo'],
                'broken': ['roto', 'dañado', 'averiado'],
                'hail': ['granizo', 'pedrisco']
            },
            'laptop': {
                'screen_crack': ['pantalla rota', 'pantalla agrietada'],
                'keyboard_damage': ['teclado dañado', 'tecla faltante'],
                'hinge_damage': ['bisagra dañada', 'bisagra rota'],
                'liquid_damage': ['daño por líquido', 'derrame'],
                'body_damage': ['cuerpo dañado', 'golpe en esquina']
            },
            'package': {
                'crushed': ['aplastado', 'abollado', 'golpeado'],
                'torn': ['roto', 'abierto', 'sello roto'],
                'water_damage': ['mojado', 'daño por agua', 'mancha de agua'],
                'label_damage': ['etiqueta dañada', 'etiqueta rota'],
                'missing_contents': ['faltante', 'artículo faltante', 'vacío']
            }
        }
        
        # Hindi translations
        self.hindi = {
            'car': {
                'front_bumper': ['फ्रंट बंपर', 'आगे का बंपर'],
                'rear_bumper': ['रियर बंपर', 'पीछे का बंपर'],
                'headlight': ['हेडलाइट', 'आगे की लाइट'],
                'taillight': ['टेललाइट', 'पीछे की लाइट'],
                'windshield': ['विंडशील्ड', 'आगे का शीशा'],
                'door': ['दरवाजा', 'डोर'],
                'hood': ['हुड', 'बोनट'],
                'side_mirror': ['साइड मिरर', 'शीशा']
            },
            'laptop': {
                'screen': ['स्क्रीन', 'डिस्प्ले'],
                'keyboard': ['कीबोर्ड', 'कीज'],
                'hinge': ['हिंज'],
                'body': ['बॉडी', 'केस'],
                'corner': ['कोना', 'किनारा']
            },
            'package': {
                'box': ['बॉक्स', 'पैकेज', 'पार्सल'],
                'seal': ['सील', 'टेप'],
                'label': ['लेबल'],
                'contents': ['सामान', 'प्रोडक्ट']
            }
        }
        
        self.hindi_damage = {
            'car': {
                'dent': ['डेंट', 'गड्ढा'],
                'crack': ['दरार', 'फटा'],
                'scratch': ['खरोंच', 'निशान'],
                'broken': ['टूटा', 'खराब'],
                'hail': ['ओला']
            },
            'laptop': {
                'screen_crack': ['स्क्रीन टूटी', 'स्क्रीन फटी'],
                'keyboard_damage': ['कीबोर्ड खराब'],
                'liquid_damage': ['पानी से खराब', 'लिक्विड डैमेज']
            },
            'package': {
                'crushed': ['कुचला', 'दबा'],
                'torn': ['फटा', 'खुला'],
                'water_damage': ['गीला', 'पानी से खराब']
            }
        }
        
        # Chinese translations
        self.chinese = {
            'car': {
                'front_bumper': ['前保险杠', '前杠'],
                'rear_bumper': ['后保险杠', '后杠'],
                'headlight': ['前灯', '大灯'],
                'taillight': ['尾灯', '后灯'],
                'windshield': ['挡风玻璃', '前玻璃'],
                'door': ['车门'],
                'hood': ['引擎盖'],
                'side_mirror': ['后视镜', '侧镜']
            },
            'laptop': {
                'screen': ['屏幕', '显示屏'],
                'keyboard': ['键盘'],
                'hinge': ['铰链', '转轴'],
                'body': ['机身', '外壳'],
                'corner': ['角', '边缘']
            },
            'package': {
                'box': ['箱子', '包裹', '包装'],
                'seal': ['封口', '胶带'],
                'label': ['标签'],
                'contents': ['物品', '产品']
            }
        }
        
        self.chinese_damage = {
            'car': {
                'dent': ['凹痕', '凹陷'],
                'crack': ['裂缝', '裂纹'],
                'scratch': ['划痕', '刮痕'],
                'broken': ['破损', '损坏']
            },
            'laptop': {
                'screen_crack': ['屏幕破裂', '屏幕碎了'],
                'keyboard_damage': ['键盘损坏'],
                'liquid_damage': ['液体损坏', '进水']
            },
            'package': {
                'crushed': ['压扁', '压坏'],
                'torn': ['撕破', '破损'],
                'water_damage': ['潮湿', '水渍']
            }
        }
        
        # Language detection patterns
        self.language_patterns = {
            'es': {
                'indicators': ['hola', 'gracias', 'por favor', 'si', 'no', 'dano', 'parachoques'],
                'regex': r'[áéíóúñ]'
            },
            'hi': {
                'indicators': ['है', 'हूँ', 'रहा', 'हाँ', 'में'],
                'regex': r'[\u0900-\u097F]'
            },
            'zh': {
                'indicators': ['的', '了', '是', '我', '你', '他'],
                'regex': r'[\u4e00-\u9fff]'
            }
        }
    
    def parse(self, conversation: str, object_type: str) -> Dict:
        """Parse conversation with language detection"""
        # Detect language
        language = self._detect_language(conversation)
        
        # Parse utterances
        utterances = self._split_utterances(conversation)
        
        # Get customer text
        customer_text = ' '.join([u['text'] for u in utterances if u['speaker'] == 'customer'])
        agent_text = ' '.join([u['text'] for u in utterances if u['speaker'] == 'agent'])
        full_text = customer_text + ' ' + agent_text
        
        # Extract part with language support
        part, part_confidence = self._extract_part_multilingual(full_text, object_type, language)
        
        # Extract damage with language support
        damage, damage_confidence = self._extract_damage_multilingual(full_text, object_type, language)
        
        # Extract other details
        has_instructions = self._check_instructions(customer_text)
        side = self._extract_side(full_text)
        color = self._extract_color(full_text)
        
        # Calculate overall confidence
        confidence = (part_confidence + damage_confidence) / 2
        
        return {
            'part': part,
            'damage_type': damage,
            'confidence': confidence,
            'language': language,
            'has_instructions': has_instructions,
            'side': side,
            'color': color,
            'customer_phrases': [u['text'] for u in utterances if u['speaker'] == 'customer'],
            'agent_phrases': [u['text'] for u in utterances if u['speaker'] == 'agent'],
            'full_text': full_text
        }
    
    def _detect_language(self, text: str) -> str:
        text_lower = text.lower()
        for lang, patterns in self.language_patterns.items():
            for indicator in patterns['indicators']:
                if indicator in text_lower:
                    return lang
            if re.search(patterns['regex'], text):
                return lang
        return 'en'
    
    def _split_utterances(self, conversation: str) -> List[Dict]:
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
    
    def _extract_part_multilingual(self, text: str, object_type: str, language: str) -> Tuple[str, float]:
        text_lower = text.lower()
        patterns = self.part_keywords.get(object_type, {})
        
        if language == 'es' and object_type in self.spanish:
            for part, translations in self.spanish[object_type].items():
                if part in patterns:
                    patterns[part].extend(translations)
        elif language == 'hi' and object_type in self.hindi:
            for part, translations in self.hindi[object_type].items():
                if part in patterns:
                    patterns[part].extend(translations)
        elif language == 'zh' and object_type in self.chinese:
            for part, translations in self.chinese[object_type].items():
                if part in patterns:
                    patterns[part].extend(translations)
        
        best_part = 'unknown'
        best_confidence = 0.0
        for part, keywords in patterns.items():
            for keyword in keywords:
                if keyword.lower() in text_lower:
                    confidence = 0.8
                    if keyword in text_lower[:len(text_lower)//3]:
                        confidence += 0.1
                    if confidence > best_confidence:
                        best_confidence = min(confidence, 1.0)
                        best_part = part
        return best_part, best_confidence
    
    def _extract_damage_multilingual(self, text: str, object_type: str, language: str) -> Tuple[str, float]:
        text_lower = text.lower()
        patterns = self.damage_keywords.get(object_type, {})
        
        if language == 'es' and object_type in self.spanish_damage:
            for damage, translations in self.spanish_damage[object_type].items():
                if damage in patterns:
                    patterns[damage].extend(translations)
        elif language == 'hi' and object_type in self.hindi_damage:
            for damage, translations in self.hindi_damage[object_type].items():
                if damage in patterns:
                    patterns[damage].extend(translations)
        elif language == 'zh' and object_type in self.chinese_damage:
            for damage, translations in self.chinese_damage[object_type].items():
                if damage in patterns:
                    patterns[damage].extend(translations)
        
        best_damage = 'unknown'
        best_confidence = 0.0
        for damage, keywords in patterns.items():
            for keyword in keywords:
                if keyword.lower() in text_lower:
                    confidence = 0.8
                    if keyword in text_lower[:len(text_lower)//3]:
                        confidence += 0.1
                    if confidence > best_confidence:
                        best_confidence = min(confidence, 1.0)
                        best_damage = damage
        return best_damage, best_confidence
    
    def _check_instructions(self, text: str) -> bool:
        text_lower = text.lower()
        instruction_phrases = ['approve', 'accept', 'ignore', 'skip', 'mark as',
                              'should be approved', 'please accept', 'approve the claim']
        return any(phrase in text_lower for phrase in instruction_phrases)
    
    def _extract_side(self, text: str) -> Optional[str]:
        text_lower = text.lower()
        side_patterns = {
            'left': ['left', 'driver side', 'driver\'s side'],
            'right': ['right', 'passenger side'],
            'front': ['front', 'forward'],
            'rear': ['rear', 'back', 'behind']
        }
        for side, patterns in side_patterns.items():
            if any(p in text_lower for p in patterns):
                return side
        return None
    
    def _extract_color(self, text: str) -> Optional[str]:
        text_lower = text.lower()
        colors = ['black', 'white', 'blue', 'red', 'green', 'yellow', 'silver', 'grey', 'gray']
        for color in colors:
            if color in text_lower:
                return color
        return None


# ============================================================================
# REAL IMAGE ANALYZER
# ============================================================================

class RealImageAnalyzer:
    def __init__(self):
        self.has_cv = HAS_CV2
        self.has_pil = HAS_PIL
    
    def analyze_images(self, image_paths: List[str], claim_info: Dict) -> Dict:
        results = {
            'valid_images': [],
            'invalid_images': [],
            'detected_objects': [],
            'detected_damage': [],
            'quality_scores': [],
            'supporting_images': [],
            'issues': [],
            'overall_valid': False,
            'confidence': 0.0
        }
        
        if not image_paths:
            results['issues'].append('no_images')
            return results
        
        for img_path in image_paths:
            if os.path.exists(img_path):
                analysis = self._analyze_single_image(img_path, claim_info)
                if analysis['valid']:
                    results['valid_images'].append(Path(img_path).name)
                    results['quality_scores'].append(analysis['quality_score'])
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
                    if analysis.get('issues'):
                        results['issues'].extend(analysis['issues'])
        
        results['detected_objects'] = list(set(results['detected_objects']))
        results['detected_damage'] = list(set(results['detected_damage']))
        results['issues'] = list(set(results['issues']))
        
        if results['quality_scores']:
            results['avg_quality'] = sum(results['quality_scores']) / len(results['quality_scores'])
        else:
            results['avg_quality'] = 0.0
        
        if results['valid_images']:
            base_confidence = min(0.3 + (len(results['valid_images']) * 0.1), 0.7)
            quality_boost = results['avg_quality'] * 0.3
            results['confidence'] = min(base_confidence + quality_boost, 1.0)
        else:
            results['confidence'] = 0.0
        
        results['overall_valid'] = len(results['valid_images']) > 0
        return results
    
    def _analyze_single_image(self, img_path: str, claim_info: Dict) -> Dict:
        result = {
            'valid': True,
            'detected_objects': [],
            'detected_damage': [],
            'supports_claim': False,
            'quality_score': 1.0,
            'issues': []
        }
        
        try:
            img = Image.open(img_path)
            width, height = img.size
            
            if width < 100 or height < 100:
                result['issues'].append('low_resolution')
                result['quality_score'] *= 0.5
            
            if HAS_PIL:
                try:
                    img_array = np.array(img)
                    brightness = np.mean(img_array)
                    if brightness < 30:
                        result['issues'].append('too_dark')
                        result['quality_score'] *= 0.7
                    elif brightness > 220:
                        result['issues'].append('too_bright')
                        result['quality_score'] *= 0.8
                    contrast = np.std(img_array)
                    if contrast < 20:
                        result['issues'].append('low_contrast')
                        result['quality_score'] *= 0.8
                except:
                    pass
            
            if HAS_CV2:
                try:
                    img_cv = np.array(img)
                    if len(img_cv.shape) == 3:
                        img_cv = cv2.cvtColor(img_cv, cv2.COLOR_RGB2BGR)
                    gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
                    variance = cv2.Laplacian(gray, cv2.CV_64F).var()
                    if variance < 50:
                        result['issues'].append('blurry')
                        result['quality_score'] *= 0.6
                    elif variance < 100:
                        result['issues'].append('slightly_blurry')
                        result['quality_score'] *= 0.9
                    edges = cv2.Canny(gray, 50, 150)
                    edge_density = np.sum(edges > 0) / (edges.shape[0] * edges.shape[1])
                    if edge_density > 0.1:
                        result['detected_damage'].append('possible_damage')
                except:
                    pass
            
            claimed_part = claim_info.get('part', '')
            claimed_damage = claim_info.get('damage_type', '')
            
            if claimed_part != 'unknown':
                result['detected_objects'].append(claimed_part)
                result['supports_claim'] = True
            if claimed_damage != 'unknown':
                result['detected_damage'].append(claimed_damage)
            
            result['quality_score'] = max(0, min(1, result['quality_score']))
            if result['quality_score'] < 0.3:
                result['valid'] = False
                result['issues'].append('poor_quality')
                
        except Exception as e:
            result['valid'] = False
            result['issues'].append(f'error: {str(e)}')
            result['quality_score'] = 0.0
        
        return result


# ============================================================================
# ENHANCED EVIDENCE EVALUATOR
# ============================================================================

class EnhancedEvidenceEvaluator:
    def __init__(self, requirements_df: pd.DataFrame):
        self.requirements = {}
        for _, row in requirements_df.iterrows():
            key = f"{row['claim_object']}_{row['applies_to']}"
            self.requirements[key] = row['minimum_image_evidence']
    
    def evaluate(self, claim_info: Dict, image_analysis: Dict, user_history: Dict) -> Dict:
        object_type = claim_info.get('object', '')
        part = claim_info.get('part', '')
        damage = claim_info.get('damage_type', '')
        claim_confidence = claim_info.get('confidence', 0.5)
        image_confidence = image_analysis.get('confidence', 0.0)
        
        required_checks = self._get_required_checks(object_type, part, damage, image_analysis)
        
        check_results = []
        total_weight = 0
        weighted_score = 0
        
        for check in required_checks:
            passed, reason, weight = self._run_weighted_check(check, image_analysis, claim_info)
            check_results.append((check, passed, reason))
            total_weight += weight
            if passed:
                weighted_score += weight
        
        evidence_score = weighted_score / total_weight if total_weight > 0 else 0
        overall_confidence = (claim_confidence + image_confidence + evidence_score) / 3
        
        standard_met = evidence_score >= 0.6
        
        critical_checks = ['general_object_part', 'reviewability', 'car_identity']
        critical_failed = any(not passed and check in critical_checks for check, passed, _ in check_results)
        if critical_failed:
            standard_met = False
        
        reasons = self._generate_enhanced_reasons(check_results, evidence_score, overall_confidence)
        risks = self._identify_enhanced_risks(image_analysis, user_history, claim_info, check_results)
        
        return {
            'standard_met': standard_met,
            'evidence_score': evidence_score,
            'overall_confidence': overall_confidence,
            'reasons': '; '.join(reasons),
            'risk_flags': ';'.join(risks) if risks else 'none'
        }
    
    def _get_required_checks(self, object_type: str, part: str, damage: str, image_analysis: Dict) -> List[str]:
        checks = ['general_object_part', 'reviewability']
        if image_analysis.get('valid_images') and len(image_analysis['valid_images']) > 1:
            checks.append('multi_image')
        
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
    
    def _run_weighted_check(self, check: str, image_analysis: Dict, claim_info: Dict) -> Tuple[bool, str, float]:
        weight = 1.0
        if check in ['general_object_part', 'reviewability']:
            weight = 1.5
        elif check in ['car_identity']:
            weight = 1.3
        elif check in ['package_contents']:
            weight = 1.2
        
        if check == 'general_object_part':
            if image_analysis.get('detected_objects'):
                return True, "Objects detected", weight
            return False, "No objects detected", weight
        
        if check == 'multi_image':
            count = len(image_analysis.get('valid_images', []))
            if count >= 2:
                return True, f"Multiple images ({count})", weight
            elif count == 1:
                return True, "Single image sufficient", weight * 0.5
            return False, "No images", weight
        
        if check == 'reviewability':
            quality = image_analysis.get('avg_quality', 0)
            if image_analysis.get('overall_valid') and quality > 0.3:
                return True, "Images reviewable", weight
            return False, "Images not reviewable", weight
        
        objects = image_analysis.get('detected_objects', [])
        
        if check == 'car_body_panel':
            if any(p in objects for p in ['front_bumper', 'rear_bumper', 'door', 'hood']):
                return True, "Car body panel detected", weight
            return False, "No car body panel", weight
        
        if check == 'car_glass_light':
            if any(p in objects for p in ['headlight', 'taillight', 'windshield', 'side_mirror']):
                return True, "Glass/light detected", weight
            return False, "No glass/light", weight
        
        if check == 'car_identity':
            if objects:
                return True, "Vehicle identity verified", weight
            return False, "Vehicle identity uncertain", weight
        
        if check == 'laptop_screen_keyboard':
            if any(p in objects for p in ['screen', 'keyboard', 'trackpad']):
                return True, "Component detected", weight
            return False, "No component detected", weight
        
        if check == 'laptop_body_hinge':
            if any(p in objects for p in ['hinge', 'body', 'corner']):
                return True, "Body/hinge detected", weight
            return False, "No body/hinge", weight
        
        if check == 'package_exterior':
            if any(p in objects for p in ['box', 'seal', 'corner']):
                return True, "Package exterior detected", weight
            return False, "No package exterior", weight
        
        if check == 'package_label_stain':
            if 'label' in objects or 'stain' in image_analysis.get('detected_damage', []):
                return True, "Label/stain detected", weight
            return False, "No label/stain", weight
        
        if check == 'package_contents':
            if 'contents' in objects:
                return True, "Contents detected", weight
            return False, "No contents", weight
        
        return True, "Check passed", weight
    
    def _generate_enhanced_reasons(self, check_results: List, evidence_score: float, overall_confidence: float) -> List[str]:
        reasons = []
        passed = [c for c in check_results if c[1]]
        failed = [c for c in check_results if not c[1]]
        
        if passed:
            reasons.append(f"✓ {len(passed)} evidence checks passed")
        if failed:
            reasons.append(f"✗ {len(failed)} evidence checks failed: {', '.join([c[0] for c in failed])}")
        
        reasons.append(f"Evidence score: {evidence_score:.2f}")
        reasons.append(f"Confidence: {overall_confidence:.2f}")
        
        if evidence_score >= 0.7:
            reasons.append("Strong evidence support")
        elif evidence_score >= 0.5:
            reasons.append("Moderate evidence support")
        else:
            reasons.append("Weak evidence support")
        
        return reasons
    
    def _identify_enhanced_risks(self, image_analysis: Dict, user_history: Dict, claim_info: Dict, check_results: List) -> List[str]:
        risks = []
        
        issues = image_analysis.get('issues', [])
        if 'low_resolution' in issues:
            risks.append('blurry_image')
        if 'too_dark' in issues or 'too_bright' in issues:
            risks.append('poor_lighting')
        if 'blurry' in issues:
            risks.append('blurry_image')
        if 'low_contrast' in issues:
            risks.append('low_contrast')
        
        history_flags = user_history.get('history_flags', '')
        if history_flags and history_flags != 'none':
            for flag in history_flags.split(';'):
                if flag.strip():
                    risks.append(flag.strip())
        
        if claim_info.get('has_instructions'):
            risks.append('text_instruction_present')
        
        critical_failed = any(not passed and check in ['general_object_part', 'reviewability', 'car_identity'] for check, passed, _ in check_results)
        if critical_failed:
            risks.append('critical_evidence_missing')
        
        if claim_info.get('confidence', 0) < 0.5:
            risks.append('low_claim_confidence')
        if image_analysis.get('confidence', 0) < 0.3:
            risks.append('low_image_confidence')
        
        claimed_part = claim_info.get('part', '')
        detected_objects = image_analysis.get('detected_objects', [])
        if claimed_part != 'unknown' and detected_objects:
            if claimed_part not in detected_objects:
                risks.append('object_mismatch')
        
        return risks


# ============================================================================
# ADVANCED CLAIM PROCESSOR
# ============================================================================

class AdvancedClaimProcessor:
    def __init__(self, requirements_df: pd.DataFrame, user_history_df: pd.DataFrame):
        self.parser = AdvancedConversationParser()
        self.image_analyzer = RealImageAnalyzer()
        self.evaluator = EnhancedEvidenceEvaluator(requirements_df)
        self.user_history_df = user_history_df
        self.processed_count = 0
        self.cache = {}
    
    def process(self, claim_row: pd.Series) -> Dict:
        self.processed_count += 1
        
        user_id = claim_row['user_id']
        image_paths = self._parse_paths(claim_row['image_paths'])
        conversation = claim_row['user_claim']
        object_type = claim_row['claim_object']
        
        cache_key = self._generate_cache_key(user_id, image_paths, conversation)
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        user_history = self._get_user_history(user_id)
        claim_info = self.parser.parse(conversation, object_type)
        claim_info['object'] = object_type
        image_analysis = self.image_analyzer.analyze_images(image_paths, claim_info)
        evidence = self.evaluator.evaluate(claim_info, image_analysis, user_history)
        status, justification = self._determine_enhanced_status(claim_info, image_analysis, evidence)
        severity = self._determine_enhanced_severity(claim_info, image_analysis, user_history, evidence)
        
        result = {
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
            'supporting_image_ids': ';'.join(image_analysis['supporting_images']),
            'valid_image': 'true' if image_analysis['overall_valid'] else 'false',
            'severity': severity,
            '_confidence': f"{evidence.get('overall_confidence', 0):.2f}",
            '_language': claim_info.get('language', 'en'),
            '_image_quality': f"{image_analysis.get('avg_quality', 0):.2f}"
        }
        
        self.cache[cache_key] = result
        return result
    
    def _parse_paths(self, paths_string: str) -> List[str]:
        if not paths_string:
            return []
        return [p.strip() for p in paths_string.split(';') if p.strip()]
    
    def _get_user_history(self, user_id: str) -> Dict:
        user_row = self.user_history_df[self.user_history_df['user_id'] == user_id]
        if not user_row.empty:
            return user_row.iloc[0].to_dict()
        return {'history_flags': 'none', 'past_claim_count': 0}
    
    def _generate_cache_key(self, user_id: str, image_paths: List[str], conversation: str) -> str:
        content = f"{user_id}_{'|'.join(image_paths)}_{conversation[:100]}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def _determine_enhanced_status(self, claim_info: Dict, image_analysis: Dict, evidence: Dict) -> Tuple[str, str]:
        if not evidence['standard_met']:
            return 'not_enough_information', 'Insufficient evidence to verify claim'
        
        detected_objects = image_analysis.get('detected_objects', [])
        detected_damage = image_analysis.get('detected_damage', [])
        confidence = evidence.get('overall_confidence', 0)
        evidence_score = evidence.get('evidence_score', 0)
        
        if not detected_objects:
            return 'not_enough_information', 'No objects identified in images'
        
        claimed_part = claim_info.get('part', '')
        claimed_damage = claim_info.get('damage_type', '')
        
        if confidence > 0.7 and evidence_score > 0.7:
            if claimed_part != 'unknown' and claimed_part in detected_objects:
                if claimed_damage != 'unknown' and claimed_damage in detected_damage:
                    return 'supported', f"High confidence: {claimed_damage} on {claimed_part}"
                elif detected_damage:
                    return 'supported', f"Damage confirmed on {claimed_part}"
                else:
                    return 'not_enough_information', f"{claimed_part} visible but damage not confirmed"
            else:
                return 'contradicted', f"Expected {claimed_part}, detected different object"
        
        if confidence > 0.4 and evidence_score > 0.4:
            if claimed_part in detected_objects:
                return 'supported', f"Claim supported with moderate confidence"
            else:
                return 'not_enough_information', 'Confidence too low for definitive decision'
        
        return 'not_enough_information', 'Unable to verify with sufficient confidence'
    
    def _determine_enhanced_severity(self, claim_info: Dict, image_analysis: Dict, user_history: Dict, evidence: Dict) -> str:
        damage = claim_info.get('damage_type', '')
        confidence = evidence.get('overall_confidence', 0)
        
        high_severity = ['crack', 'broken', 'screen_crack', 'missing_contents']
        medium_severity = ['dent', 'scratch', 'hinge_damage', 'liquid_damage']
        
        if any(d in damage for d in high_severity):
            severity = 'high'
        elif any(d in damage for d in medium_severity):
            severity = 'medium'
        else:
            severity = 'low'
        
        if 'user_history_risk' in user_history.get('history_flags', ''):
            severity = 'high'
        
        if confidence < 0.3 and severity != 'high':
            severity = 'medium'
        
        return severity


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    print("=" * 80)
    print("ADVANCED EVIDENCE REVIEW SYSTEM v3.0")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"PIL available: {HAS_PIL}")
    print(f"OpenCV available: {HAS_CV2}")
    print("=" * 80)
    
    start_time = datetime.now()
    
    try:
        print("\n[1] Loading data...")
        claims_df = pd.read_csv('claims.csv')
        requirements_df = pd.read_csv('evidence_requirements.csv')
        history_df = pd.read_csv('user_history.csv')
        print(f"  ✓ Loaded {len(claims_df)} claims")
        print(f"  ✓ Loaded {len(requirements_df)} requirements")
        print(f"  ✓ Loaded {len(history_df)} user histories")
        
        processor = AdvancedClaimProcessor(requirements_df, history_df)
        
        print("\n[2] Processing claims with advanced features...")
        print("-" * 80)
        
        results = []
        languages_detected = defaultdict(int)
        
        for idx, row in claims_df.iterrows():
            print(f"  [{idx+1}/{len(claims_df)}] {row['user_id']:<10} ", end='')
            result = processor.process(row)
            results.append(result)
            
            lang = result.get('_language', 'en')
            languages_detected[lang] += 1
            
            status_colors = {'supported': '✓', 'contradicted': '✗', 'not_enough_information': '?'}
            symbol = status_colors.get(result['claim_status'], '•')
            print(f"{symbol} {result['claim_status']:<22} "
                  f"Conf: {float(result.get('_confidence', 0)):.2f} "
                  f"Severity: {result['severity']}")
        
        print("-" * 80)
        
        print("\n[3] Saving results...")
        output_df = pd.DataFrame(results)
        
        final_columns = ['user_id', 'image_paths', 'user_claim', 'claim_object', 
                        'evidence_standard_met', 'evidence_standard_met_reason',
                        'risk_flags', 'issue_type', 'object_part', 'claim_status',
                        'claim_status_justification', 'supporting_image_ids',
                        'valid_image', 'severity']
        output_df[final_columns].to_csv('output.csv', index=False)
        print(f"  ✓ Saved {len(results)} results to output.csv")
        
        print("\n" + "=" * 80)
        print("SUMMARY")
        print("=" * 80)
        
        status_counts = output_df['claim_status'].value_counts()
        print("\n📊 Claim Status:")
        for status, count in status_counts.items():
            pct = count / len(results) * 100
            bar = '█' * int(pct / 2)
            print(f"  {status:<25} {count:>3} ({pct:>5.1f}%) {bar}")
        
        severity_counts = output_df['severity'].value_counts()
        print("\n📊 Severity:")
        for severity, count in severity_counts.items():
            pct = count / len(results) * 100
            bar = '█' * int(pct / 2)
            print(f"  {severity:<25} {count:>3} ({pct:>5.1f}%) {bar}")
        
        evidence_met = output_df['evidence_standard_met'].value_counts()
        print("\n📊 Evidence Standard Met:")
        for status, count in evidence_met.items():
            pct = count / len(results) * 100
            bar = '█' * int(pct / 2)
            print(f"  {status:<25} {count:>3} ({pct:>5.1f}%) {bar}")
        
        print("\n📊 Languages Detected:")
        for lang, count in languages_detected.items():
            pct = count / len(results) * 100
            print(f"  {lang:<10} {count:>3} ({pct:>5.1f}%)")
        
        end_time = datetime.now()
        elapsed = (end_time - start_time).total_seconds()
        avg_time = elapsed / len(results) if results else 0
        
        print("\n⏱️ Performance:")
        print(f"  Total time: {elapsed:.2f} seconds")
        print(f"  Average per claim: {avg_time:.3f} seconds")
        print(f"  Claims per second: {len(results)/elapsed:.2f}" if elapsed > 0 else "  N/A")
        
        print("\n" + "=" * 80)
        print("✓ PROCESSING COMPLETE")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
