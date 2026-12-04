import json
import re
import os

ARABIC_STOPWORDS = set([
    # Prepositions & Conjunctions
    "في", "من", "على", "إلى", "عن", "أن", "إن", "كان", "كانت", "قد", "لقد", 
    "كل", "بعض", "غير", "بين", "حتى", "إذا", "إلا", "أو", "ثم", "بل", "و", 
    "ف", "ب", "ل", "ك", "أما", "إما", "أي", "أيها", "حيث", "حيثما", "كيف", 
    "كيفما", "متى", "ماذا", "لماذا", "لو", "لولا", "لوما", "ليت", "لعل", "لكن", 
    "لكنّ", "ليس", "ما", "لا", "لم", "لن", "ولا", "ولم", "ولن", "وما", "وإن", 
    "وأن", "وقد", "وكان", "وكانت", "ومن", "وفي", "وعلى", "وهو", "وهي", "وهم", 
    "وهذا", "وهذه", "أو", "ثم", "حتى", "بل", "غير", "سوى", "بينما", "بينما",
    
    # Pronouns 
    "هو", "هي", "هما", "هم", "هن", "أنت", "أنتم", "أنتن", "أنا", "نحن", 
    "أنتِ", "أنتما", "إياه", "إياها", "إياهم", "إياهما", "إياهن", "إياك", 
    "إياكم", "إياكما", "إياكن", "إيانا", "إياي",
    
    # Demonstrative Pronouns
    "هذا", "هذه", "ذلك", "تلك", "هؤلاء", "أولئك", "الذي", "التي", "الذين", 
    "اللاتي", "اللذان", "اللتان", "اللذين", "اللتين", "اللواتي",
    
    # Relative Pronouns & Interrogatives
    "ما", "من", "ماذا", "متى", "أين", "كيف", "كم", "أي", "أيّ", "أيان",
    
    # Common auxiliary/quantifier words
    "كل", "بعض", "جميع", "كلا", "كلتا", "نفس", "نفسه", "نفسها", "نفسي", 
    "أجمع", "عامة", "خاصة", "عدة", "عدد", "غير", "سوى", "دون", "بعد", "قبل", 
    "أمام", "خلف", "تحت", "فوق", "حول", "خلال", "ضد", "مع", "عند", "لدى", 
    "لدي", "لديه", "لدينا", "عندما", "عندئذ", "حين", "حينما", "وقت", "أثناء",
    
    # Negations & affirmations
    "لا", "لم", "لن", "ما", "ليس", "غير", "نعم", "بلى", "أجل", "كلا", "حاشا",
    
    # Month and day words (if not relevant to classification)
    "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", 
    "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر",
    
    # Common verb forms that act as stopwords (very generic)
    "كان", "كانت", "يكون", "تكون", "أصبح", "أضحى", "أمسى", "ظل", "بات", 
    "صار", "ليس", "ما زال", "لا يزال", "ما برح", "ما انفك", "ما فتئ",
    
    # Miscellaneous filler words
    "أيضا", "أيضاً", "جدا", "فقط", "كذلك", "كذا", "هكذا", "هنا", "هناك", 
    "هنالك", "ثم", "ثمة", "أولا", "أولاً", "ثانيا", "ثانياً", "ثالثا", 
    "ثالثاً", "أخيرا", "أخيراً", "الآن", "الان", "اليوم", "أمس", "غدا", 
    "صباحا", "مساء", "ليلا", "نهارا"
])

def clean_text(text):
    text = re.sub(r'[ً-ٰ]', '', text) 
    text = re.sub(r'[أإآ]', 'ا', text)
    text = re.sub(r'ى', 'ي', text)    
    text = re.sub(r'ة', 'ه', text)
    text = re.sub(r'[^ء-ي\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()

    return text

def process_corpus():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(base_dir, '..', '..'))

    input_file = os.path.join(project_root, 'data', 'raw', 'books.jsonl')
    # 🌟 Noms des deux fichiers de sortie
    output_clean_file = os.path.join(project_root, 'data', 'raw', 'books_clean_text.jsonl')
    output_tokens_file = os.path.join(project_root, 'data', 'raw', 'books_tokens.jsonl')

    print(f"lecture des donnees brutes : {input_file}")
    if not os.path.exists(input_file):
        print("fichier introuvable !!!")
        return

    # On ouvre les deux fichiers de sortie en même temps
    with open(input_file, 'r', encoding='utf-8') as f_in, \
         open(output_clean_file, 'w', encoding='utf-8') as f_clean, \
         open(output_tokens_file, 'w', encoding='utf-8') as f_tokens:
        
        for line in f_in:
            if not line.strip(): continue
            book = json.loads(line)

            raw_text = book.get('text', '')
            if not raw_text: continue

            # Nettoyage
            clean_txt = clean_text(raw_text)
            
            # Tokenisation
            tokens = re.findall(r'\S+', clean_txt)
            tokens_cleaned = [token for token in tokens if token not in ARABIC_STOPWORDS]
            
            #  Préparation des deux versions du livre
            # Version 1 : Pour le TF-IDF / Word2Vec (clean_text)
            book_clean = book.copy() # On copie le dictionnaire pour ne pas mélanger
            book_clean['clean_text'] = ' '.join(tokens_cleaned)
            del book_clean['text'] # On supprime l'ancien texte brut
            f_clean.write(json.dumps(book_clean, ensure_ascii=False) + '\n')

            # Version 2 : Pour le Comptage de Mots (tokens)
            book_tokens = book.copy()
            book_tokens['tokens'] = tokens_cleaned
            del book_tokens['text']
            f_tokens.write(json.dumps(book_tokens, ensure_ascii=False) + '\n')

            print(f" Traitee : {book['title']} ({len(tokens_cleaned)} mots)")

    print(f"\n🎉 Prétraitement terminé !")
    print(f"Fichier 'clean_text' généré : {output_clean_file}")
    print(f"Fichier 'tokens' généré : {output_tokens_file}")
     
if __name__ == "__main__":
    process_corpus()