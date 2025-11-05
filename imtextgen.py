# -*- coding: utf-8 -*-
"""
Created on Thu Jan 23 16:25:12 2025

@author: nhowe, with Colab Gemini
"""

from PIL import Image, ImageDraw, ImageFont
import os
import matplotlib.pyplot as plt
import numpy as np

''' BELOW THIS DOCSTRING IS STUFF ADDED TO MAKE THIS WORK ''' 
import platform

_font_cache = {}

def get_font_path(font_name):
    """Return a font path that works on Windows, macOS, or Linux (fuzzy search with caching)."""
    import platform, os

    if font_name in _font_cache:
        return _font_cache[font_name]

    # Map Comic Sans and Garamond → Comic Neue
    font_aliases = {
        "Charter": "Charter",
        "Cochin": "Cochin",
    }
    normalized_name = font_name.lower()
    font_name = font_aliases.get(normalized_name, font_name)

    system = platform.system()
    search_folders = []
    if system == "Windows":
        search_folders = [os.path.join(os.environ["WINDIR"], "Fonts")]
    elif system == "Darwin":  # macOS
        search_folders = [
            ".", 
            "/System/Library/Fonts",
            "/Library/Fonts",
            os.path.expanduser("~/Library/Fonts")
        ]
    else:  # Linux
        search_folders = [
            ".", 
            "/usr/share/fonts",
            "/usr/local/share/fonts",
            os.path.expanduser("~/.fonts")
        ]

    # Try exact and fuzzy match
    found_path = None
    for folder in search_folders:
        if not os.path.isdir(folder):
            continue
        for file in os.listdir(folder):
            if font_name.lower() in file.lower() and file.lower().endswith((".ttf", ".ttc", ".otf")):
                found_path = os.path.join(folder, file)
                break
        if found_path:
            break

    if not found_path:
        # Try specific Comic Neue paths if installed manually
        comic_neue_candidates = [
            "/Library/Fonts/ComicNeue-Regular.ttf",
            "/Library/Fonts/Comic Neue Regular.ttf",
            os.path.expanduser("~/Library/Fonts/ComicNeue-Regular.ttf"),
            os.path.expanduser("~/Library/Fonts/Comic Neue Regular.ttf"),
        ]
        for potential_path in comic_neue_candidates:
            if os.path.exists(potential_path):
                found_path = potential_path
                break

    if not found_path:
        print(f"⚠️ Font '{font_name}' not found. Using fallback (Helvetica).")
        found_path = "/System/Library/Fonts/Helvetica.ttc"



''' END OF ADDED CODE   ''' 









def get_character_size_pil(font, character):
  """Calculates the printed size of a character using an ImageFont object.

  Args:
    font: An ImageFont object loaded using ImageFont.truetype.
    character: The character to measure.

  Returns:
    A tuple containing the width and height of the character in pixels.
  """

  # Get the bounding box of the character.
  ascent, descent = font.getmetrics()
  (width, baseline), (offset_x, offset_y) = font.font.getsize(character)

  # Calculate the total height.
  height = ascent + descent

  return width, height


def render_text_to_image(text, font_name, font_size, image_width, margin=10, text_color=(0, 0, 0), line_space=10):
    """
    Renders text to an image with line breaks and calculated height using a system font.

    Args:
        text: The text string to render.
        font_name: Name of the system font (e.g., 'Arial').
        font_size: Font size in points.
        image_width: Width of the output image in pixels.
        margin: Margin around the text in pixels (default: 10).
        text_color: Color of the text (default: black).

    Returns:
        A PIL Image object.
    """

    # Find the system font file
#    font_path = os.path.join(os.environ['WINDIR'], 'Fonts', font_name + '.ttf')
    ''' NEW LINE OF CODE THAT SHOULD MAKE THE ABOVE CODE WORK '''
    font_path = get_font_path(font_name)
    ''' END OF NEW CODE  '''
    # Create a temporary image to calculate text height
    temp_image = Image.new("RGB", (image_width, 1), color="white")
    temp_draw = ImageDraw.Draw(temp_image)
    # Use font_path here
    font = ImageFont.truetype(font_path, font_size)

    # Split the text into lines and calculate total height
    lines = []
    words = text.split()
    current_line = ""
    total_height = 0
    for word in words:
        # Use font.getmask().getbbox() here
        bbox = font.getmask(current_line + word).getbbox()
        if bbox is not None and bbox[2] <= image_width - 2 * margin: 
            current_line += word + " "
        else:
            lines.append(current_line)
            # Use font.getmask().getbbox() here
            bbox = font.getmask(current_line).getbbox()
            if bbox is not None:
                total_height += bbox[3]  
            current_line = word + " "
    lines.append(current_line)
    # Use font.getmask().getbbox() here
    bbox = font.getmask(current_line).getbbox()
    if bbox is not None:
        total_height += bbox[3] 



    # Create the final image with calculated height
    image_height = total_height + 2 * margin
    image = Image.new("RGB", (image_width, image_height), color="white")
    draw = ImageDraw.Draw(image)

    # Draw the lines of text, use font_path here as well
    y = margin
    for line in lines:
        # Use font.getmask().getbbox() here
        bbox = font.getmask(line).getbbox()
        if bbox is not None:
            line_width = bbox[2]  
            line_height = bbox[3] 
        x = (image_width - line_width) // 2
        draw.text((x, y), line, font=font, fill=text_color)
        y += line_height

    return image

def test_render():
    # Example usage
    text = "This is a long text string that will be rendered to an image with line breaks."
    font_name = "Arial"  # Use the name of the system font
    font_size = 20
    image_width = 400
    image = render_text_to_image(text, font_name, font_size, image_width)
    plt.imshow(image)
    #image.save("text_image.png")
    

def render_text_to_image_with_font_mapping(text, font_mapping, default_font_name, font_size, image_width, margin=10, text_color=(0, 0, 0), line_skip=10):

 
    # Load fonts
    fonts = {char: ImageFont.truetype(get_font_path(font_name), font_size)
             for char, font_name in font_mapping.items()}
    default_font = ImageFont.truetype(get_font_path(default_font_name), font_size)
    
    # Calculate total height and split into lines, considering font heights
    lines = []
    current_line = ""
    total_height = 0
    current_width = 0
    max_ascent_current_line = 0  # Track max char height for current line
    max_descent_current_line = 0  # Track max char height for current line

    for char in text:
        font = fonts.get(char, default_font)
        ascent, descent = font.getmetrics()
        (width, baseline), (offset_x, offset_y) = font.font.getsize(char)

        if current_width + width <= image_width - 2 * margin:
            current_line += char
            current_width += width
            max_ascent_current_line = max(max_ascent_current_line, ascent)
            max_descent_current_line = max(max_descent_current_line, descent)
        else:
            lines.append((current_line, max_ascent_current_line, max_descent_current_line))  # Store line and its max char height
            total_height += max_ascent_current_line+max_descent_current_line+line_skip
            current_line = char
            current_width = width
            max_ascent_current_line = ascent    # Reset for new line
            max_descent_current_line = descent  # Reset for new line

    lines.append((current_line, max_ascent_current_line, max_descent_current_line))  # Add the last line
    total_height += max_ascent_current_line+max_descent_current_line

    # Create the final image
    image_height = total_height + 2 * margin
    image = Image.new("RGB", (image_width, image_height), color="white")
    draw = ImageDraw.Draw(image)

    # Draw the text with adjusted y-coordinates
    x, y = margin, margin
    for line_text, line_max_ascent, line_max_descent in lines:
        y += line_max_ascent  # Move to next line based on max height
        for char in line_text:
            font = fonts.get(char, default_font)
            #ascent, descent = font.getmetrics()
            #(left, top, right, bottom) = font.getbbox(char)
            (width, baseline), (offset_x, offset_y) = font.font.getsize(char)

            # Adjust y-coordinate for vertical alignment
            draw.text((x, y), char, font=font, fill=text_color, anchor='ls')

            x += width
        y += line_max_descent+line_skip
        x = margin  # Reset x for new line

    return image 
#move these to the bottom of the function to fix indenting issues. WAS ORGINALLY AT THE TOP OF THIS FUNCTION 

    """
    Renders text to an image with line breaks, calculated height, and per-character font mapping.
    Adjusts y-coordinates to make the text appear more level and handles word spacing.

    Args:
        text: The text string to render.
        font_mapping: A dictionary mapping characters to font names (e.g., {'a': 'Arial', 'b': 'Times New Roman'}).
        default_font_name: The font name to use for characters not in the mapping.
        font_size: Font size in points.
        image_width: Width of the output image in pixels.
        margin: Margin around the text in pixels (default: 10).
        text_color: Color of the text (default: black).

    Returns:
        A PIL Image object.
    """

  #  def get_font_path(font_name):
  #      return os.path.join(os.environ['WINDIR'], 'Fonts', font_name + '.ttf')
''' NEW LINE OF CODE THAT SHOULD MAKE THE ABOVE CODE WORK '''
  #      return get_font_path(font_name)
''' END OF NEW CODE  '''
    # Load fonts
  

def render_wrapped_text_to_image_with_font_mapping(text, font_mapping, image_width, margin=10, text_color=(0, 0, 0), line_skip=10):

    fonts = {}
    for char, (font_name, font_size) in font_mapping.items():
        try:
            font_path = get_font_path(font_name)
            if font_path is not None and os.path.exists(font_path):
                fonts[char] = ImageFont.truetype(font_path, font_size)
            else:
                print(f"⚠️ Font not found for '{font_name}', using default font.")
                fonts[char] = ImageFont.load_default()
        except Exception as e:
            print(f"⚠️ Could not load font '{font_name}': {e}")
            fonts[char] = ImageFont.load_default()


    ''' END OF NEW coDE  ''' 
    #old code
    #fonts = {char: ImageFont.truetype(get_font_path(font_name), font_size)
    #         for char, (font_name,font_size) in font_mapping.items()}
    #end of old code
    
    default_font_name, default_font_size = font_mapping.get(None, ("Arial", 48))
    default_font_path = get_font_path(default_font_name)
    if default_font_path and os.path.exists(default_font_path):
        default_font = ImageFont.truetype(default_font_path, default_font_size)
    else:
        print(f"⚠️ Default font '{default_font_name}' not found, using fallback.")
        default_font = ImageFont.load_default()

    
    #old code 
    # = ImageFont.truetype(get_font_path(font_mapping[None][0]), font_mapping[None][1])
    #end of old code 
    
    
    # Calculate total height and split into lines, considering font heights
    lines = []
    current_line = ""
    current_word = ""
    total_height = 0
    current_width = 0
    word_width = 0
    word_ascent = 0
    word_descent = 0
    max_ascent_current_line = 0  # Track max char height for current line
    max_descent_current_line = 0  # Track max char height for current line

    for char in text+"\n":
        font = fonts.get(char, default_font)
        ascent, descent = font.getmetrics()
        (width, baseline), (offset_x, offset_y) = font.font.getsize(char)
        if not (char==' ' or char=='\t' or char=='\n'):
            current_word += char
            word_width += width
            word_ascent = max(word_ascent, ascent)
            word_descent = max(word_descent, descent)
        else:
            if current_width + word_width <= image_width - 2 * margin:
                current_line += current_word+" "
                current_width += word_width+width
                max_ascent_current_line = max(max_ascent_current_line, word_ascent)
                max_descent_current_line = max(max_descent_current_line, word_descent)
            else:
                lines.append((current_line[:-1], max_ascent_current_line, max_descent_current_line))  # Store line and its max char height
                total_height += max_ascent_current_line+max_descent_current_line+line_skip
                current_line = current_word+" "
                current_width = word_width+width
                max_ascent_current_line = word_ascent    # Reset for new line
                max_descent_current_line = word_descent  # Reset for new line
            if char=='\n':
                lines.append((current_line[:-1], max_ascent_current_line, max_descent_current_line))  # Store line and its max char height
                total_height += max_ascent_current_line+max_descent_current_line+line_skip
                current_line = ""
                current_width = 0
                max_ascent_current_line = 0    # Reset for new line
                max_descent_current_line = 0  # Reset for new line
            current_word = ""
            word_width = 0
            word_ascent = 0
            word_descent = 0
    
    #lines.append((current_line[:-1], max_ascent_current_line, max_descent_current_line))  # Add the last line
    #total_height += max_ascent_current_line+max_descent_current_line

    # Create the final image
    image_height = total_height + 2 * margin
    image = Image.new("RGB", (image_width, image_height), color="white")
    draw = ImageDraw.Draw(image)

    # Draw the text with adjusted y-coordinates
    x, y = margin, margin
    for line_text, line_max_ascent, line_max_descent in lines:
        y += line_max_ascent  # Move to next line based on max height
        for char in line_text:
            font = fonts.get(char, default_font)
            #ascent, descent = font.getmetrics()
            #(left, top, right, bottom) = font.getbbox(char)
            (width, baseline), (offset_x, offset_y) = font.font.getsize(char)

            # Adjust y-coordinate for vertical alignment
            draw.text((x, y), char, font=font, fill=text_color, anchor='ls')

            x += width
        y += line_max_descent+line_skip
        x = margin  # Reset x for new line

    return image

#the comments below were orginall  at the VERY TOP OF THE FUNCTION 

"""
Renders text to an image with line breaks, calculated height, and per-character font mapping.
Adjusts y-coordinates to make the text appear more level and handles word spacing.

Args:
    text: The text string to render.
    font_mapping: A dictionary mapping characters to font names (e.g., {'a': 'Arial', 'b': 'Times New Roman'}).
    default_font_name: The font name to use for characters not in the mapping.
    font_size: Font size in points.
    image_width: Width of the output image in pixels.
    margin: Margin around the text in pixels (default: 10).
    text_color: Color of the text (default: black).

Returns:
A PIL Image object.
"""

  #  def get_font_path(font_name):
  #      return os.path.join(os.environ['WINDIR'], 'Fonts', font_name + '.ttf')
''' NEW LINE OF CODE THAT SHOULD MAKE THE ABOVE CODE WORK '''
  #      return get_font_path(font_name)
''' END OF NEW CODE  '''

    # Load fonts
''' NEW CODE '''

from lorem import lorem
from random import random
import string
import PIL.ImageOps  
import pickle  

def generate_images(n):
    # first generate styles
    shift = {}
    for letter in string.ascii_lowercase:
        shift[letter] = random()
        shift[letter.upper()] = shift[letter] 

    # then generate images
    lines = lorem.split('\n')[0::2]
    date = np.zeros((n,1))
    assert(len(lines)>=n)
    for i, l in enumerate(lines):
        if i>n:
            break
        date[i] = random()
        ''' CODE ADDED TO MAKE THINGS WORK '''
        font_mapping = {None: ('Comic Neue',76)}
        for letter in string.ascii_lowercase:
            font_mapping[letter] = ('Comic Neue',72) if date[i] < shift[letter] else ('Garamond',96)
            shift[letter.upper()] = shift[letter] 
        ''' END OF NEW CODDING ''' 
        #font_mapping = {None: ('Comic',76)}
        #for letter in string.ascii_lowercase:
            #font_mapping[letter] = ('Comic',72) if date[i] < shift[letter] else ('Gara',96)
            #shift[letter.upper()] = shift[letter] 
        img = render_wrapped_text_to_image_with_font_mapping(lines[i], font_mapping, 2000)
        output_folder = "/Users/jaharah/Documents/Data/GeneratedImages"
        os.makedirs(output_folder, exist_ok=True)
        PIL.ImageOps.invert(img).save(os.path.join(output_folder, f"im{i:03d}.png"))

        
        
        
        # old code 
        #PIL.ImageOps.invert(img).save(f'C:/Users/nhowe/Documents/Code/SEMI/GenText/im{i:03d}.png')
        #end of old code 
    with open("date.pkl", "wb") as file:
        pickle.dump((date,shift), file)


def test_fmrender():
# Example usage
    text = "This is a long tricky string that will be rendered to an image with some line breaks."
    font_mapping = {
        'a': ('Menlo', 76),
        'e': ('Garamond', 96), 
        'i': ('Menlo', 76), 
        's': ('Comic Sans MS', 72), 
        'r': ('Comic Sans MS', 72),
        None: ('Garamond', 96)
        }
    # Orginal :
        #'a': ('Menlo', 76),
        #'e': ('Gara', 96), 
        #'i': ('Consola', 76), 
        #'s': ('Comic', 72), 
        #'r': ('Comic', 72),
        #None: ('Gara', 96)
    image_width = 2000
    image = render_wrapped_text_to_image_with_font_mapping(text, font_mapping, image_width)
    plt.imshow(image)
    #image.save("text_image_with_font_mapping.png")
    
    
if __name__ == "__main__":
    #test_fmrender()
    date = generate_images(100)