class Node:
    key: list
    child: list
    is_leaf: bool

    def __init__(self, is_leaf=True):
        self.is_leaf = is_leaf
        self.key = list()
        self.child = list()

    def __str__(self):
        return f'{self.key}'

class BTree:
    root: Node
    t: int

    def __init__(self, t):
        self.root = Node()
        self.t = t

    def insert(self, key):
        node = self.root
        if len(node.key) == (2 * self.t) - 1:
            self._split_root()
        self._insert_nonfull(self.root, key)

    def search(self, key):
        return self._search(self.root, key)

    def delete(self, key):
        return

    def _delete(self, node: Node, key):
        index = 0

        while index < len(node.key) and node.key[index] < key:
            index = index + 1

        # case 01
        if node.is_leaf and node.key[index] == key:
            node.key.remove(index)

        # case 02
        if not node.is_leaf and node.key[index] == key:
            if len(node.child[index]) >= self.t:
                node_p = self._predecessor(node)
                pre = node_p.key[-1]
                self._delete(node_p, pre)
                node.key[index] = pre

            if len(node.child[index]) == (self.t - 1) and len(node.child[index+1]) >= self.t:
                node_s = self._successor(node)
                suc = node_s.key[0]
                self._delete(node_s, suc)
                node.key[index] = suc

            if len(node.child[index]) == (self.t - 1) and len(node.child[index+1]) == (self.t - 1):
                self._merge(node.child[index], node.child[index+1], key)
                node.key.remove(index)
                node.child.remove(index+1)
                self._delete(node.child[index], key)

        # case 03
        if not node.is_leaf and node.key[index] != key:
            if len(node.child[index+1]) == (self.t - 1):
                sib = node.child[index]
                if len(sib.key) == (self.t - 1) and len(node.child) > (index + 2):
                    sib = node.child[index+2]
                # redistribuicao de chaves

    def _merge(self, node1: Node, node2: Node, key):
        node1.key += [key]
        node1.key += node2.key
        node1.child += node2.child

    def _predecessor(self, node: Node):
        if node.is_leaf:
            return node
        return self._predecessor(node.child[-1])

    def _successor(self, node: Node):
        if node.is_leaf:
            return node
        return self._successor(node.child[0])

    def _search(self, node, key):
        index = 0
        while index < len(node.key) and node.key[index] < key:
            index = index + 1
        # key is in node
        if index < len(node.key) and node.key[index] == key:
            return node, index
        # key is not in node and node does not have a child, otherwords, key is not in the tree
        if node.is_leaf:
            return None
        # key is not in node but node have childs, so key must be in some of these: recursive call!!!
        return self._search(node.child[index], key)

    def _split_child(self, node, index_child):
        l_child = node.child[index_child]
        r_child = Node(l_child.is_leaf)

        # chave promovida = t - 1
        promoted_key = l_child.key[self.t-1]
        # l_child.key = [0..2t-2], |[0..2t-2]| = 2t-2 - 0 + 1 = 2t-1
        # |[0..t-2]| + |[t-1]| + |[t..2t-2]|
        # ( t - 1  ) + ( 1   ) + ( t - 1   )
        # 2t-2+1=2t-1
        # l_child tem 2t - 1 elementos [0..2t-2], iremos passar os [t..2t-2]  elementos para r_child
        r_child.key = l_child.key[self.t:]

        if not l_child.is_leaf:
            # child nao eh folha, seu irmao nao sera folha: copiar filhos
            # child[0..t-1] corresponde aos key[0..t-2]
            # child[0] | key[0] | child[1] | key[1] | ... | child[i] | key[i] | ... | child[n] | key[n] | child[n+1]
            # < child[0] | key[0] | child[1] | ... | key[t-2] | child[t-1] > - key[t-1] -  < child[t] | key[t] | ... | child[2t-1]>
            r_child.child = l_child.child[self.t:]
        # l_child.key = l_child.key[0..t-2]
        l_child.key = l_child.key[:self.t-1]

        index = 0
        while index < len(node.key) and node.key[index] < promoted_key:
            index = index + 1

        node.key.insert(index, promoted_key)
        node.child.insert(index+1, r_child)

    def _split_root(self):
        new_root = Node(False)
        new_root.child.append(self.root)
        self.root = new_root
        self._split_child(self.root, 0)

    def _insert_nonfull(self, node, key):
        index = 0
        # node nao está cheio
        # novos elementos sao sempre colocados nas folhas
        # modificacoes de elementos que sao nós intermediarios
        # acontecem por meio de splits e merges
        if node.is_leaf:
            while index < len(node.key) and node.key[index] < key:
                index = index + 1
            node.key.insert(index, key)
        else:
            # achando o filho certo para qual key irá ser inserido
            while index < len(node.key) and node.key[index] < key:
                index = index + 1
            if len(node.child[index].key) == (2 * self.t) - 1:
                self._split_child(node, index)
                # node.key receberá um valor menor que node.key[index]
                # entregue pelo filho node.child[index]
                # node.key[index] será uma nova chave que pode ser maior
                # ou menor que key
                if node.key[index] < key:
                    index = index + 1
            # chamada recursiva para o filho certo: node.child[index]
            self._insert_nonfull(node.child[index], key)

    def __str__(self):
        level_output: dict[int, str] = dict()
        is_visited: set[Node] = set()
        max_level = 0
        def str_aux(level, node):
            nonlocal level_output, is_visited, max_level
            if level > max_level:
                max_level = level

            if level_output.get(level) is None:
                level_output[level] = ''

            level_output[level] += f' {node}'
            is_visited.add(node)

            for child in node.child:
                if child not in is_visited:
                    str_aux(level+1, child)

        str_aux(0, self.root)

        output = ''
        for i in range(max_level + 1):
            output += level_output[i] + '\n'
        return output
