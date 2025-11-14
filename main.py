import random
from b_tree import BTree

def main() -> None:
    t = int(input())
    b_tree = BTree(t)
    insert_elements = list(range(50))
    random.shuffle(insert_elements)

    for element in insert_elements:
        b_tree.insert(element)
        print(t)

if __name__ == '__main__':
    main()
