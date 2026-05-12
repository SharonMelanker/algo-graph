import heapq

# --------------------------------------------------------------------- Question 1 --------------------------------------------------------------------- 
def make_freq_dict(data: str) -> dict[chr, int]:
    freq = {}
    for character in data:
        if not character in freq:
            freq[character] = 1
        else:
            freq[character] += 1
    return freq

class Node:
    def __init__(self, char, freq, left, right):
        self.char = char
        self.freq = freq
        self.left = left
        self.right = right
        if char is not None:
            self.min_char = char
        else:
            self.min_char = min(left.min_char, right.min_char)

    def __lt__(self, other):
        if self.freq != other.freq:
            return self.freq < other.freq
        return self.min_char > other.min_char
        


def make_char_heap(freq: dict[str, int]) -> list[Node]:
    heap = []
    for key in freq:
        heap.append(Node(char = key, freq = freq[key], left = None, right = None))
    heapq.heapify(heap)
    return heap

def make_char_tree (heap: list):
    while len(heap) > 1:
        node1 = heapq.heappop(heap)
        node2 = heapq.heappop(heap)

        new_node = Node(char = None, freq = node1.freq + node2.freq, left = node1, right = node2)
        heapq.heappush(heap, new_node)
    return heap[0]

def make_codes_aux(codes, current_node, current_code, lengths):
    if current_node == None:
        return
    
    if(current_node.char != None):
        codes[current_node.char] = current_code
        lengths.append((len(current_code), current_node.freq, current_node.char))
    make_codes_aux(codes, current_node.right, current_code + '1', lengths)
    make_codes_aux(codes, current_node.left, current_code + '0', lengths)
 
 
def make_naive_codes(root: Node):
    codes = {}
    lengths = []
    make_codes_aux(codes, root, '',lengths)
    return codes, lengths

def generate_encoded_text(codes, text):
    encoded_text = ''
    for c in text:
        encoded_text = encoded_text + codes[c]
    return encoded_text

def make_cannonical_codes(lengths):
    codes = {}
    first_length, _, first_char = lengths[0]
    previous_length = first_length
    val = 0
    codes[first_char] = "0" * first_length
    for length,_, char in lengths[1:]:
        val = (val + 1) << (length - previous_length)
        codes[char] = format(val, f"0{length}b")
        previous_length = length

    return codes


def encode_text (text: str) -> tuple[str, dict[str, str]]:
    if(len(text) == 0):
        return ('', {})
    freq = make_freq_dict(data = text)
    heap = make_char_heap(freq)
    root = make_char_tree(heap)
    if root.char != None:
        final_codes = {root.char: "0"}
    else:
        _, lengths = make_naive_codes(root)
        lengths.sort(key=lambda x: (x[0],-x[1], x[2]))
        final_codes = make_cannonical_codes(lengths)
    encoded_text = generate_encoded_text(final_codes, text) 
    return (encoded_text, final_codes)

def create_inverse_codes(codes):
    inverse_codes = {}
    for key in codes:
        val = codes[key]
        inverse_codes[val] = key
    return inverse_codes

def decode_text (encoded_text: str, codes: dict[str, str]) -> str:
    current_word = ''
    decoded_text = ''
    inverse_codes = create_inverse_codes(codes)
    for c in encoded_text:
        current_word = current_word + c
        if current_word in inverse_codes:
            decoded_text += inverse_codes[current_word]
            current_word = ''
    return decoded_text


# --------------------------------------------------------------------- Question 2 ---------------------------------------------------------------------

def make_adjacency_list(adj_matrix):
    adj_list = {}
    
    for i in range(len(adj_matrix)):
        for j in range(len(adj_matrix)):
            if adj_matrix[i][j]:
                if i not in adj_list:
                    adj_list[i] = []
                adj_list[i].append(j)
    
    return adj_list

def get_centers (adj_list: list[list[int]]) -> int:
    n = len(adj_list)
    
    if n == 1:
        return list(adj_list.keys())
    if n == 2:
        return list(adj_list.keys())
    
    degree = {}
    for node in adj_list:
        degree[node] = len(adj_list[node])

    remaining = set(adj_list.keys())
    
    while len(remaining) > 2:
        current_leaves = []
        for node in remaining:
            if degree[node] == 1:
                current_leaves.append(node)

        if not current_leaves:
            break

        for leaf in current_leaves:
            remaining.remove(leaf)
            
            for neighbor in adj_list[leaf]:
                if neighbor in remaining:
                    degree[neighbor] -= 1
    
    return sorted(remaining)

def calculate_string(adj_list, current_node, parent = -1):
    children = []
    for neighbor in adj_list[current_node]:
        if neighbor == parent:
            continue
        child_str, grands = calculate_string(adj_list, neighbor, current_node)
        children.append((child_str, neighbor, grands))
    children.sort(key = lambda x: x[0]) # sorting children by label will help us generate an isomorphism by traversing the tree
    label = "("
    for c in children:
        label += c[0]
    label += ")"
    return label, children


def are_isomorphic (tree_1: list[list[bool]], tree2: list[list[bool]]) -> bool:
    len1 = len(tree_1)
    len2 = len(tree2)
    if(len1 != len2):
        return False
    if(len1 <= 3):
        return True
    tree1_list = make_adjacency_list(tree_1)
    tree2_list = make_adjacency_list(tree2) 
    tree1_centers = get_centers(tree1_list)
    tree2_centers = get_centers(tree2_list)
    tree1_root = tree1_centers[0]

    tree1_string, _ = calculate_string(adj_list = tree1_list, current_node = tree1_root)
    for tree2_root in tree2_centers:
        tree2_string, _ = calculate_string(adj_list = tree2_list, current_node = tree2_root)
        if tree1_string == tree2_string:
            return True
    return False

def build_iso(iso, root1, children1, root2, children2):
    for i in range(len(children1)):
        _, child1, grands1 = children1[i]
        _, child2, grands2 = children2[i]
        build_iso(iso, child1, grands1, child2, grands2)
    iso[root1] = (root1, root2)


def mapping_isomorphic (tree_1: list[list[bool]], tree2: list[list[bool]]) -> list[tuple[int, int]]:
    len1 = len(tree_1)
    len2 = len(tree2)
    if(len1 != len2):
        return []
    if(len1 == 0):
        return []
    if(len1 == 1):
        return [(0,0)]
    
    tree1_list = make_adjacency_list(tree_1)
    tree2_list = make_adjacency_list(tree2) 
    tree1_centers = get_centers(tree1_list)
    tree1_root = tree1_centers[0]
    tree2_centers = get_centers(tree2_list)
    tree1_string, root1_children = calculate_string(adj_list = tree1_list, current_node = tree1_root)
    iso = [(0,0)] * len(tree_1)
    for tree2_root in tree2_centers:
        tree2_string, root2_children = calculate_string(adj_list = tree2_list, current_node = tree2_root)
        if tree1_string == tree2_string:
            build_iso(iso, tree1_root, root1_children, tree2_root, root2_children)
            return iso
    return []


