import os
import re

# Definición de rutas relativas
INPUT_FILE = os.path.join("..", "Historia_Oral_Bogota_V4_Borrador.md")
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
            r'corrientazo²',
            'XYZFTNACPMXYZ',
            r'corrientazo\footnote{También \textit{corriente} o, en registro humorístico, \textit{ACPM} (por el combustible diésel: el almuerzo entendido como recarga de energía para la jornada). Almuerzo económico y estandarizado ---sopa, principio, proteína, arroz, jugo--- ofrecido por establecimientos populares a los trabajadores presenciales de cualquier unidad de negocio. Unidad básica de la economía alimentaria bogotana prepandémica.}'
        ),
        (
            r'SCADA¹',
            'XYZFTNSCADAXYZ',
            r'SCADA\footnote{Sigla de \textit{Supervisory Control and Data Acquisition} (Control Supervisorio y Adquisición de Datos). Se refiere a los sistemas informáticos diseñados para supervisar, controlar y automatizar infraestructuras y procesos industriales complejos (como las redes de acueducto y la distribución de energía eléctrica) a distancia, operando de manera autónoma sin requerir personal humano continuo.}'
        ),
        (
            r'sardinos³',
            'XYZFTNSARDINOXYZ',
            r'sardinos\footnote{En el habla bogotana, adolescente o persona muy joven. El término no guarda relación alguna con la industria pesquera.}'
        ),
        (
            r'flux⁴',
            'XYZFTNFLUXXYZ',
            r'flux\footnote{Red social de tercera generación, dominante en la década de 2020, que combinaba foros de discusión temáticos, servidores comunitarios cerrados y video vertical de reproducción automática. Tras la Alerta Sanitaria de Nivel V operó sin ningún tipo de moderación de contenido, humana ni algorítmica.}'
        ),
        (
            r'sótano\.⁵',
            'XYZFTNRUTINAXYZ',
            r'sótano.\footnote{Ronda rutinaria de aproximadamente treinta minutos que consistía en el conteo de los vehículos, la verificación de su estado y la búsqueda de movimientos en las cámaras. Ocasionalmente ingresaban animales de la calle ---ratas, gatos, perros pequeños, casi siempre perdidos y desorientados---, a los que se les daba agua antes de llamar a la línea distrital de atención animal. El deponente aclaró que no sabía si la línea seguía funcionando para esa fecha, ``pero la rutina es la rutina''.}'
        ),
        (
            r'perico⁶',
            'XYZFTNPERICOXYZ',
            r'perico\footnote{En Bogotá, café con una pequeña cantidad de leche, servido en taza pequeña. El transcriptor considera pertinente la aclaración, dado que el mismo término designa, en otros contextos del argot local, un estupefaciente. La señora Marta vendía café.}'
        ),
        (
            r'teléfonos rugerizados⁷',
            'XYZFTNRUGERIZADOXYZ',
            r'teléfonos rugerizados\footnote{Dispositivos de resistencia de grado militar, entre los bienes más cotizados de la economía del trueque durante el colapso. Suelen contar con la certificación MIL-STD-810 del ejército estadounidense ---resisten caídas directas sobre concreto, vibraciones extremas, congelamiento y calor extremo--- y con sellado IP69K contra agua y polvo, superior al IP68 de los teléfonos comerciales: soportan chorros de agua a alta presión y vapor. Mientras un teléfono corriente traía baterías de 4.500 a 5.000 mAh, los rugerizados partían de los 6.000 mAh y algunos modelos superaban los 10.000 o 20.000 mAh, pensados para pasar días enteros en la montaña o en obra sin ver un cargador. Los de gama profesional ---como los de la marca CAT (Caterpillar)--- integraban herramientas ausentes en cualquier teléfono convencional: cámaras térmicas con tecnología FLIR, medidores láser de distancia, sensores de calidad del aire y linternas de alta potencia. Los modelos con cámara térmica adquirieron un valor particular tras la Noche N: eran la única forma barata de comprobar, a distancia, si un cuerpo conservaba temperatura.}'
        ),
        (
            r'maleza\.⁸',
            'XYZFTNHOSPITALXYZ',
            r'maleza.\footnote{El pabellón original de la Fundación Hospital San Carlos fue levantado a finales de los años cuarenta como sanatorio para enfermos de tuberculosis, en lo que entonces era la periferia rural del sur de Bogotá. Cuando la institución construyó su torre moderna, el edificio fundacional quedó atrapado en un litigio de patrimonio arquitectónico que impedía tanto demolerlo como intervenirlo. La ciudad creció a su alrededor y el bosque lo reclamó. Los vecinos del sector lo llamaban, simplemente, ``las ruinas''.}'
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
        
        # Detener la lectura si llegamos a la sección de notas al pie finales
        if "NOTAS DEL TRANSCRIPTOR" in line_strip:
            if current_paragraph:
                p_text = " ".join(current_paragraph)
                p_text = process_paragraph_text(p_text)
                if lettrine_next_paragraph:
                    p_text = apply_lettrine(p_text)
                latex_content.append(p_text + "\n\n")
                current_paragraph = []
            break
            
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
