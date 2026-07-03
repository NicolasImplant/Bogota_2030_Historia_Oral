import os
import re

# Definición de rutas relativas
INPUT_FILE = os.path.join("..", "Historia_Oral_Bogota_BOG-2030-ALFA_Final.md")
OUTPUT_FILE = "content.tex"

def escape_latex_special_chars(text):
    """Escapa los caracteres que rompen la compilación de LaTeX en texto normal."""
    # Guardar temporalmente las etiquetas que convertiremos más adelante
    # Para evitar que se escapen por error
    text = text.replace("\\", "\\textbackslash{}")
    
    # Escapar % (muy común en el texto por "90%" y "100%")
    text = re.sub(r'(?<!\\)%', r'\%', text)
    
    # Escapar &
    text = re.sub(r'(?<!\\)&', r'\&', text)
    
    # Escapar $
    text = re.sub(r'(?<!\\)\$', r'\$', text)
    
    # Escapar #
    text = re.sub(r'(?<!\\)#', r'\#', text)
    
    return text

def convert_markdown_formatting(text):
    """Convierte negritas y cursivas de Markdown a sintaxis LaTeX."""
    # Convertir negritas (**texto**)
    text = re.sub(r'\*\*(.*?)\*\*', r'\\textbf{\1}', text)
    text = re.sub(r'__(.*?)__', r'\\textbf{\1}', text)
    
    # Convertir cursivas (*texto*)
    text = re.sub(r'\*(.*?)\*', r'\\textit{\1}', text)
    text = re.sub(r'_(.*?)_', r'\\textit{\1}', text)
    
    return text

def hide_footnotes(text):
    """Reemplaza los patrones de notas al pie con marcadores temporales limpios."""
    footnotes_map = {}
    
    # Lista de tuplas (patrón_regex, clave_placeholder, contenido_footnote)
    configs = [
        (
            r'\\\*\(añadir nota al pie: desambiguacion de corrientazo, ACPM, almuerzo economico y estandarizado para trabajadores presenciales con salarios competitivos, y de cualquier unidad de negocio\)',
            'XYZFTNACPMXYZ',
            r'\footnote{ACPM / Corrientazo: Almuerzo económico y estandarizado muy popular en Bogotá para trabajadores de oficina o presenciales, típicamente compuesto por sopa, arroz, carne, ensalada y bebida.}'
        ),
        (
            r'\\\*\(nota al pie: desambiguar SCADA como sistema de supervision, control y adquisicion de datos para la automatizacion de servicios publicos\)',
            'XYZFTNSCADAXYZ',
            r'\footnote{SCADA: Sigla de \textit{Supervisory Control and Data Acquisition} (Control Supervisorio y Adquisición de Datos). Se refiere a los sistemas informáticos diseñados para supervisar, controlar y automatizar infraestructuras y procesos industriales complejos (como las redes de acueducto y la distribución de energía eléctrica) a distancia, operando de manera autónoma sin requerir personal humano continuo.}'
        ),
        (
            r'\(Nota al pie, que es sardino\?\)',
            'XYZFTNSARDINOXYZ',
            r'\footnote{Sardino: Expresión coloquial colombiana surgida a mediados del siglo XX para referirse a un adolescente o joven, equivalente a "muchacho" o "pelao".}'
        ),
        (
            r'\(nota al pie: red social inventada para la historia: combina la naturaleza de reddit con discord e instagram\)',
            'XYZFTNFLUXXYZ',
            r'\footnote{Flux: Red social ficticia que combinaba la lógica de foros abiertos, servidores de chat privado y publicaciones de video vertical para evadir la moderación algorítmica gubernamental en 2030.}'
        ),
        (
            r'\(nota al pie, rutinario 30 min, consiste en el conteo de vehiculos, su estados, y la busqueda movimientos, a veces se meten algunos animales de la calle, ratas, gatos, perros pequeños casi siempre pedidos y desorientados, les damos agua, y llamamos a la linea que atiende los casos, no sabia si funcionaba aun, pero la rutina es la rutina\)',
            'XYZFTNRUTINAXYZ',
            r'\footnote{La rutina de la portería incluía el conteo nocturno de vehículos y la inspección de movimientos inusuales, además de dar cobijo ocasional a mascotas perdidas que huían del gélido asfalto bogotano.}'
        ),
        (
            r'\(desambiguar como el cafe con leche al pie de pagina\)',
            'XYZFTNPERICOXYZ',
            r'\footnote{Perico: Expresión colombiana para designar un café con leche pequeño, servido típicamente caliente en puestos de calle o panaderías locales.}'
        ),
        (
            r'\(Añadir una nota al pie con una reseña corta de porque el hospital de san carlos tiene un gemelo abandonado\)',
            'XYZFTNHOSPITALXYZ',
            r'\footnote{El Hospital Antiguo de San Carlos, erigido en la década de 1940 para pacientes de tuberculosis pulmonar, quedó en abandono definitivo en los años 90 debido a litigios patrimoniales y falta de presupuesto, siendo fagocitado por el Bosque de San Carlos.}'
        )
    ]
    
    for pattern, placeholder, replacement in configs:
        if re.search(pattern, text):
            text = re.sub(pattern, placeholder, text)
            footnotes_map[placeholder] = replacement
            
    return text, footnotes_map

def restore_footnotes(text, footnotes_map):
    """Restaura los marcadores temporales por las notas al pie reales de LaTeX."""
    for placeholder, replacement in footnotes_map.items():
        text = text.replace(placeholder, replacement)
    return text

def process_paragraph_text(p_text):
    """Aplica la transformación completa de párrafo escapando y manteniendo la integridad de las notas."""
    p_text, ftn_map = hide_footnotes(p_text)
    p_text = convert_markdown_formatting(escape_latex_special_chars(p_text))
    p_text = restore_footnotes(p_text, ftn_map)
    return p_text

def apply_lettrine(paragraph):
    """Aplica la macro \lettrine al primer carácter de un párrafo."""
    # Limpiar espacios
    paragraph = paragraph.strip()
    if not paragraph:
        return paragraph
        
    # Ignorar si es un título o ya tiene lettrine
    if paragraph.startswith('\\') or paragraph.startswith('%'):
        return paragraph
        
    # Encontrar la primera letra real
    match = re.match(r'^([A-ZÁÉÍÓÚÑ])([a-záéíóúñ]+|\b)(.*)$', paragraph)
    if match:
        cap, resto, final = match.groups()
        return f"\\lettrine{{{cap}}}{{{resto}}}{final}"
        
    # Caso especial para diálogos o comillas al inicio
    match_quote = re.match(r'^("|\'\s*|\\[a-zA-Z]+|\d\.\s*)([A-ZÁÉÍÓÚÑ])([a-záéíóúñ]+)(.*)$', paragraph)
    if match_quote:
        prefix, cap, resto, final = match_quote.groups()
        # Ponemos el prefijo antes o dentro, en novelas se suele poner la capitular con la letra
        return f"{prefix}\\lettrine{{{cap}}}{{{resto}}}{final}"
        
    return paragraph

def main():
    print(f"Abriendo archivo Markdown: {INPUT_FILE}")
    if not os.path.exists(INPUT_FILE):
        print(f"Error: El archivo {INPUT_FILE} no existe.")
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    latex_content = []
    current_paragraph = []
    
    in_preamble = True  # Omitir el encabezado del archivo MD hasta la Parte I
    lettrine_next_paragraph = False # Bandera para aplicar capitular al inicio de secciones
    
    for line in lines:
        line_strip = line.strip()
        
        # Saltar las líneas de preámbulo iniciales del documento hasta encontrar la Parte I
        if in_preamble:
            if "## **PARTE I" in line_strip:
                in_preamble = False
            else:
                continue
                
        # Procesar encabezados de Parte (Convertir en \chapter)
        # Formato: ## **PARTE I: LA ANATOMÍA DEL METAL**
        if line_strip.startswith("## ") or line_strip.startswith("##**"):
            # Si hay un párrafo acumulado, guardarlo
            if current_paragraph:
                p_text = " ".join(current_paragraph)
                p_text = process_paragraph_text(p_text)
                if lettrine_next_paragraph:
                    p_text = apply_lettrine(p_text)
                    lettrine_next_paragraph = False
                latex_content.append(p_text + "\n\n")
                current_paragraph = []
                
            # Extraer el título
            clean_title = line_strip.replace("##", "").replace("**", "").strip()
            # Dividir en "Parte I" y el nombre
            if ":" in clean_title:
                part_num, part_name = clean_title.split(":", 1)
                # No incrementamos automáticamente el contador si usamos \chapter* o \chapter
                # Usar \chapter para numerar de forma automática
                latex_content.append(f"\\chapter{{{part_name.strip()}}}\n\n")
            else:
                latex_content.append(f"\\chapter{{{clean_title}}}\n\n")
            continue
            
        # Procesar encabezados de Testimonio (Convertir en \section)
        # Formato: ### **TESTIMONIO DE ALEJANDRO...**
        if line_strip.startswith("### ") or line_strip.startswith("###**"):
            if current_paragraph:
                p_text = " ".join(current_paragraph)
                p_text = process_paragraph_text(p_text)
                if lettrine_next_paragraph:
                    p_text = apply_lettrine(p_text)
                    lettrine_next_paragraph = False
                latex_content.append(p_text + "\n\n")
                current_paragraph = []
                
            clean_section = line_strip.replace("###", "").replace("**", "").strip()
            # Convertir a mayúsculas pequeñas elegantes
            latex_content.append(f"\\section{{{clean_section.title()}}}\n\\markright{{{clean_section.title()}}}\n\n")
            lettrine_next_paragraph = True # El siguiente párrafo físico tendrá una capitular hermosa
            continue

        # Línea en blanco indica fin de párrafo
        if not line_strip:
            if current_paragraph:
                p_text = " ".join(current_paragraph)
                p_text = process_paragraph_text(p_text)
                
                # Reemplazar diálogos que inician con guiones largos de MD a LaTeX
                if p_text.startswith("—") or p_text.startswith("—"):
                    p_text = re.sub(r'^[—–—]\s*', r'\\dialogo ', p_text)
                
                # Reemplazar acotaciones de testimonios del tipo "[Risas amargas]"
                p_text = re.sub(r'\\\[(.*?)\\\]', r'\\textit{[\1]}', p_text)
                p_text = re.sub(r'\[(.*?)\]', r'\\textit{[\1]}', p_text)

                if lettrine_next_paragraph:
                    p_text = apply_lettrine(p_text)
                    lettrine_next_paragraph = False
                
                latex_content.append(p_text + "\n\n")
                current_paragraph = []
            continue

        # Ignorar firmas de fin de registro
        if "FIN DEL REGISTRO" in line_strip or "FIN DEL CAPÍTULO" in line_strip:
            if current_paragraph:
                p_text = " ".join(current_paragraph)
                p_text = process_paragraph_text(p_text)
                latex_content.append(p_text + "\n\n")
                current_paragraph = []
            latex_content.append("\\vspace*{1.0cm}\n\\centering\\scshape --- Fin del Registro Narrativo ---\n\\normalfont\\vspace*{0.5cm}\n\n")
            continue
            
        if "NOTA DE LA COMISIÓN:" in line_strip:
            if current_paragraph:
                p_text = " ".join(current_paragraph)
                p_text = process_paragraph_text(p_text)
                latex_content.append(p_text + "\n\n")
                current_paragraph = []
            # Crear sección de nota final
            clean_note = line_strip.replace("NOTA DE LA COMISIÓN:", "").strip()
            latex_content.append("\\cleardoublepage\n\\chapter*{Nota Editorial Final}\n")
            latex_content.append(f"\\textit{{{convert_markdown_formatting(escape_latex_special_chars(clean_note))}}}\n\n")
            continue

        # Acumular texto del párrafo
        current_paragraph.append(line_strip)

    # Procesar último párrafo si quedó pendiente
    if current_paragraph:
        p_text = " ".join(current_paragraph)
        p_text = process_paragraph_text(p_text)
        if lettrine_next_paragraph:
            p_text = apply_lettrine(p_text)
        latex_content.append(p_text + "\n\n")

    # Guardar en archivo content.tex
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.writelines(latex_content)

    print(f"Archivo de contenido generado con éxito: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
