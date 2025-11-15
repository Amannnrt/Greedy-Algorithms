# Compression steps:
"""
1. Build frequency dictionary of characters.
2. Build a min-heap based on frequencies.
3. Build Huffman tree by merging two smallest nodes repeatedly.
4. Traverse tree to assign binary codes to characters.
5. Convert the input text into a bit-string using these codes.
6. Pad bit-string to make length multiple of 8.
7. Store padding info in first 8 bits.
8. Convert final bit-string to bytes and write to file.
"""

# Decompression steps:
"""
1. Read binary file and convert bytes → bit-string.
2. Extract first 8 bits to know padding size.
3. Remove padding.
4. Decode bit-string using reverse Huffman map.
5. Write original text to output file.
"""

import os
import heapq

class HuffmanCoding:
    def __init__(self, path):
        self.path = path
        self.heap = []              # For building min-heap
        self.codes = {}             # Mapping: char -> binary code
        self.reverse_mapping = {}   # Mapping: binary code -> char

    # --------------------------
    # Node used in Huffman tree
    # --------------------------
    class HeapNode:
        def __init__(self, char, freq):
            self.char = char
            self.freq = freq
            self.left = None
            self.right = None

        def __lt__(self, other):
            return self.freq < other.freq

        def __eq__(self, other):
            if other is None:
                return False
            if not isinstance(other, HuffmanCoding.HeapNode):
                return False
            return self.freq == other.freq

    # Step 1: Count frequencies of each character
    def make_frequency_dict(self, text):
        frequency = {}
        for char in text:
            frequency[char] = frequency.get(char, 0) + 1
        return frequency

    # Step 2: Create min-heap using the frequency map
    def make_heap(self, frequency):
        for key in frequency:
            node = self.HeapNode(key, frequency[key])
            heapq.heappush(self.heap, node)

    # Step 3: Merge nodes to create Huffman tree
    def merge_codes(self):
        while len(self.heap) > 1:
            node1 = heapq.heappop(self.heap)
            node2 = heapq.heappop(self.heap)

            merged = self.HeapNode(None, node1.freq + node2.freq)
            merged.left = node1
            merged.right = node2

            heapq.heappush(self.heap, merged)

    # Step 4: Recursively assign codes
    def make_code_helper(self, node, current_code):
        if node is None:
            return

        # If leaf node → store code
        if node.char is not None:
            self.codes[node.char] = current_code
            self.reverse_mapping[current_code] = node.char
            return

        self.make_code_helper(node.left, current_code + "0")
        self.make_code_helper(node.right, current_code + "1")

    def make_codes(self):
        root = heapq.heappop(self.heap)
        self.make_code_helper(root, "")

    # Step 5: Encode entire text using assigned codes
    def get_encoded_text(self, text):
        encoded_text = ""
        for character in text:
            encoded_text += self.codes[character]
        return encoded_text

    # Step 6 & 7: Pad encoded text + store padding info
    def pad_encoded_text(self, encoded_text):
        extra_padding = 8 - (len(encoded_text) % 8)
        for i in range(extra_padding):
            encoded_text += "0"

        padded_info = "{0:08b}".format(extra_padding)
        encoded_text = padded_info + encoded_text
        return encoded_text

    # Step 8: Convert bit-string into bytes
    def get_byte_array(self, padded_encoded_text):
        b = bytearray()
        for i in range(0, len(padded_encoded_text), 8):
            byte = padded_encoded_text[i:i+8]
            b.append(int(byte, 2))
        return b

    # MAIN COMPRESS FUNCTION
    def compress(self):
        filename, file_extension = os.path.splitext(self.path)
        output_path = filename + ".bin"

        with open(self.path, 'r') as file, open(output_path, 'wb') as output:
            text = file.read().rstrip()

            frequency = self.make_frequency_dict(text)
            self.make_heap(frequency)
            self.merge_codes()
            self.make_codes()

            encoded_text = self.get_encoded_text(text)
            padded_encoded_text = self.pad_encoded_text(encoded_text)
            b = self.get_byte_array(padded_encoded_text)

            output.write(bytes(b))

        print("Compressed")
        return output_path

    # Remove padding and return original encoded text
    def remove_padding(self, bit_string):
        padded_info = bit_string[:8]
        extra_padding = int(padded_info, 2)

        bit_string = bit_string[8:]                # remove padding info
        encoded_text = bit_string[:-extra_padding] # remove added padding
        return encoded_text

    # Decode bit-string back to original text
    def decode_text(self, encoded_text):
        current_code = ""
        decoded_text = ""

        for bit in encoded_text:
            current_code += bit
            if current_code in self.reverse_mapping:
                decoded_text += self.reverse_mapping[current_code]
                current_code = ""

        return decoded_text
    
        #decompression
    def decompress(self, input_path):
        filename, file_extension = os.path.splitext(input_path)
        output_path = filename + "_decompressed.txt"

        with open(input_path, 'rb') as file, open(output_path, 'w') as output:
            bit_string = ""

            # Convert file bytes → bits
            byte = file.read(1)
            while byte:
                byte_val = ord(byte)
                bits = bin(byte_val)[2:].rjust(8, '0')
                bit_string += bits
                byte = file.read(1)

            encoded_text = self.remove_padding(bit_string)
            decoded_text = self.decode_text(encoded_text)

            output.write(decoded_text)

        print("Decompressed")
        return output_path
