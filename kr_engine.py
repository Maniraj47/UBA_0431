# kr_engine.py (replace/merge into existing file)
from typing import List, Dict, Tuple, Union, Optional, Any
import re, copy

Term = Union[str, Tuple]
Subst = Dict[str, Term]
VAR_RE = re.compile(r'^[A-Z_][A-Za-z0-9_]*$')

def is_variable(x: str) -> bool:
    return bool(VAR_RE.match(x))

def parse_atom(s: str):
    s = s.strip()
    m = re.match(r'([a-zA-Z_][A-Za-z0-9_]*)\s*\((.*)\)$', s)
    if not m:
        return (s,)
    pred = m.group(1)
    args = [arg.strip() for arg in split_args(m.group(2))]
    return tuple([pred] + args)

def split_args(s: str) -> List[str]:
    return [p.strip() for p in s.split(',')] if s.strip() else []

def atom_to_str(atom: Tuple) -> str:
    if len(atom) == 1:
        return atom[0]
    return f"{atom[0]}({', '.join(atom[1:])})"

def is_var_name(x: str) -> bool:
    return isinstance(x, str) and is_variable(x)

def unify(x: Term, y: Term, theta: Optional[Subst]=None) -> Optional[Subst]:
    if theta is None: theta = {}
    if isinstance(x,str): x=(x,)
    if isinstance(y,str): y=(y,)
    if x[0] != y[0] or len(x)!=len(y):
        return None
    for xi, yi in zip(x[1:], y[1:]):
        theta = unify_term(xi, yi, theta)
        if theta is None: return None
    return theta

def unify_term(x: str, y: str, theta: Subst) -> Optional[Subst]:
    if is_var_name(x):
        return unify_var(x, y, theta)
    if is_var_name(y):
        return unify_var(y, x, theta)
    if x == y: return theta
    return None

def unify_var(var: str, x: str, theta: Subst) -> Optional[Subst]:
    if var in theta:
        return unify_term(theta[var], x, theta)
    if is_var_name(x) and x in theta:
        return unify_term(var, theta[x], theta)
    theta2 = theta.copy()
    theta2[var] = x
    return theta2

def rename_vars(atom: Tuple, uid: int):
    def rename(x):
        if is_var_name(x): return f"{x}_{uid}"
        return x
    if len(atom)==1: return (rename(atom[0]),)
    return tuple([atom[0]] + [rename(a) for a in atom[1:]])

class KnowledgeBase:
    def __init__(self):
        self.facts: List[Tuple] = []
        self.rules: List[Tuple[Tuple, List[Tuple]]] = []
        self.built_in_predicates = {
            'sum': self._eval_sum,
            'product': self._eval_product,
            'greater': self._eval_greater,
            'less': self._eval_less,
            'equal': self._eval_equal,
            'even': self._eval_even,
            'odd': self._eval_odd,
            'prime': self._eval_prime,
            'divisible': self._eval_divisible,
        }

    def add_fact(self, atom_text: str):
        atom = parse_atom(atom_text)
        self.facts.append(atom)

    def add_rule(self, head_text: str, body_texts: List[str]):
        head = parse_atom(head_text)
        body = [parse_atom(b) for b in body_texts]
        self.rules.append((head, body))

    def load_from_text(self, text: str):
        for raw in text.splitlines():
            line = raw.split('#',1)[0].strip()
            if not line: continue
            line = line.rstrip('.').strip()
            if ':-' in line:
                head, body = line.split(':-',1)
                body_parts = [b.strip() for b in body.split(',')]
                self.add_rule(head.strip(), body_parts)
            else:
                self.add_fact(line)

    def __repr__(self):
        s = "Facts:\n" + "\n".join(atom_to_str(a) for a in self.facts) + "\nRules:\n"
        s += "\n".join(f"{atom_to_str(h)} :- {', '.join(atom_to_str(b) for b in body)}" for h,body in self.rules)
        return s

    # new: ask_with_proof returns list of dicts {substitution, proof}
    def ask_with_proof(self, query_text: str, max_solutions: int=20) -> List[Dict[str,Any]]:
        goal = parse_atom(query_text)
        results = []
        for theta, proof in self._bc_or_with_proof([goal], {} , []):
            # normalize theta to simple mapping (strip renamed var suffixes if any)
            cleaned = {}
            for k,v in theta.items():
                # keep only original var names before underscore if possible
                if '_' in k:
                    orig = k.split('_')[0]
                else:
                    orig = k
                # if v like 'mary' or 'X_...'
                if isinstance(v, str) and '_' in v:
                    v = v.split('_')[0]
                cleaned[orig] = v
            results.append({"substitution":cleaned, "proof": proof})
            if len(results) >= max_solutions:
                break
        return results

    def _bc_or_with_proof(self, goals: List[Tuple], theta: Subst, proof_stack: List[str]):
        if not goals:
            yield theta, proof_stack
            return
        first, rest = goals[0], goals[1:]

        # Check if it's a built-in predicate
        if len(first) > 0 and first[0] in self.built_in_predicates:
            evaluator = self.built_in_predicates[first[0]]
            theta_prime = evaluator(list(first[1:]), copy.deepcopy(theta))
            if theta_prime is not None:
                step = f"built-in: {atom_to_str(first)}"
                for res_theta, res_proof in self._bc_or_with_proof(rest, theta_prime, proof_stack + [step]):
                    yield res_theta, res_proof
            return

        # try facts
        for fact in self.facts:
            theta_prime = unify(first, fact, copy.deepcopy(theta))
            if theta_prime is not None:
                step = f"fact: {atom_to_str(fact)}"
                for res_theta, res_proof in self._bc_or_with_proof(rest, theta_prime, proof_stack + [step]):
                    yield res_theta, res_proof

        # try rules
        for (head, body) in self.rules:
            uid = id((head, body))
            head_r = rename_vars(head, uid)
            body_r = [rename_vars(b, uid) for b in body]
            theta_head = unify(first, head_r, copy.deepcopy(theta))
            if theta_head is not None:
                step = f"rule: {atom_to_str(head)} :- {', '.join(atom_to_str(b) for b in body)}"
                new_goals = body_r + rest
                for res_theta, res_proof in self._bc_or_with_proof(new_goals, theta_head, proof_stack + [step]):
                    yield res_theta, res_proof

    # Built-in arithmetic predicates
    def _eval_sum(self, args: List[str], theta: Subst) -> Optional[Subst]:
        """sum(X, A, B) - X is A + B"""
        if len(args) != 3:
            return None
        x, a, b = args
        try:
            a_val = int(theta.get(a, a))
            b_val = int(theta.get(b, b))
            result = a_val + b_val
            if is_var_name(x):
                theta_new = theta.copy()
                theta_new[x] = str(result)
                return theta_new
            elif int(x) == result:
                return theta
        except:
            pass
        return None

    def _eval_product(self, args: List[str], theta: Subst) -> Optional[Subst]:
        """product(X, A, B) - X is A * B"""
        if len(args) != 3:
            return None
        x, a, b = args
        try:
            a_val = int(theta.get(a, a))
            b_val = int(theta.get(b, b))
            result = a_val * b_val
            if is_var_name(x):
                theta_new = theta.copy()
                theta_new[x] = str(result)
                return theta_new
            elif int(x) == result:
                return theta
        except:
            pass
        return None

    def _eval_greater(self, args: List[str], theta: Subst) -> Optional[Subst]:
        """greater(A, B) - A > B"""
        if len(args) != 2:
            return None
        try:
            a_val = int(theta.get(args[0], args[0]))
            b_val = int(theta.get(args[1], args[1]))
            return theta if a_val > b_val else None
        except:
            return None

    def _eval_less(self, args: List[str], theta: Subst) -> Optional[Subst]:
        """less(A, B) - A < B"""
        if len(args) != 2:
            return None
        try:
            a_val = int(theta.get(args[0], args[0]))
            b_val = int(theta.get(args[1], args[1]))
            return theta if a_val < b_val else None
        except:
            return None

    def _eval_equal(self, args: List[str], theta: Subst) -> Optional[Subst]:
        """equal(A, B) - A == B"""
        if len(args) != 2:
            return None
        try:
            a_val = int(theta.get(args[0], args[0]))
            b_val = int(theta.get(args[1], args[1]))
            return theta if a_val == b_val else None
        except:
            return None

    def _eval_even(self, args: List[str], theta: Subst) -> Optional[Subst]:
        """even(N) - N is even"""
        if len(args) != 1:
            return None
        try:
            n = int(theta.get(args[0], args[0]))
            return theta if n % 2 == 0 else None
        except:
            return None

    def _eval_odd(self, args: List[str], theta: Subst) -> Optional[Subst]:
        """odd(N) - N is odd"""
        if len(args) != 1:
            return None
        try:
            n = int(theta.get(args[0], args[0]))
            return theta if n % 2 != 0 else None
        except:
            return None

    def _eval_prime(self, args: List[str], theta: Subst) -> Optional[Subst]:
        """prime(N) - N is prime"""
        if len(args) != 1:
            return None
        try:
            n = int(theta.get(args[0], args[0]))
            if n < 2:
                return None
            for i in range(2, int(n**0.5) + 1):
                if n % i == 0:
                    return None
            return theta
        except:
            return None

    def _eval_divisible(self, args: List[str], theta: Subst) -> Optional[Subst]:
        """divisible(A, B) - A is divisible by B"""
        if len(args) != 2:
            return None
        try:
            a_val = int(theta.get(args[0], args[0]))
            b_val = int(theta.get(args[1], args[1]))
            return theta if b_val != 0 and a_val % b_val == 0 else None
        except:
            return None
