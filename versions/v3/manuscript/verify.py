import itertools
import json
import math
from fractions import Fraction


def polynomial_product(first, second):
    result = [0] * (len(first) + len(second) - 1)
    for first_index, first_value in enumerate(first):
        for second_index, second_value in enumerate(second):
            result[first_index + second_index] += first_value * second_value
    return result


def characteristic_polynomial(matrix):
    order = len(matrix)
    result = [0] * (order + 1)
    for permutation in itertools.permutations(range(order)):
        inversions = sum(
            permutation[first_index] > permutation[second_index]
            for first_index in range(order)
            for second_index in range(first_index + 1, order)
        )
        term = [(-1) ** inversions]
        for row, column in enumerate(permutation):
            factor = [-matrix[row][column], 1] if row == column else [-matrix[row][column]]
            term = polynomial_product(term, factor)
        for index, coefficient in enumerate(term):
            result[index] += coefficient
    return result


def cycle_matrix(order, signless):
    matrix = [[0] * order for _ in range(order)]
    for vertex in range(order):
        matrix[vertex][vertex] = 2
        matrix[vertex][(vertex + 1) % order] = 1 if signless else -1
        matrix[vertex][(vertex - 1) % order] = 1 if signless else -1
    return matrix


def quadratic_product(first, second):
    rational = first[0] * second[0] + 5 * first[1] * second[1]
    radical = first[0] * second[1] + first[1] * second[0]
    return rational, radical


def check_small_graphs():
    totals = {}
    eligible_total = 0
    for order in range(1, 7):
        edges = list(itertools.combinations(range(order), 2))
        eligible = 0
        for mask in range(1 << len(edges)):
            degrees = [0] * order
            for index, (first_vertex, second_vertex) in enumerate(edges):
                if mask & (1 << index):
                    degrees[first_vertex] += 1
                    degrees[second_vertex] += 1
            if min(degrees) < 3:
                continue
            eligible += 1
            maximum = max(degrees)
            degree_sum = sum(degrees)
            degree_factor = sum(degree * (degree - 1) for degree in degrees)
            bound = Fraction(maximum - 1, maximum) * degree_factor
            trace = sum((degree - 2) ** 2 for degree in degrees) + degree_sum
            assert bound - trace >= degree_sum - 3 * order >= 0
        totals[str(order)] = eligible
        eligible_total += eligible
    return {'orders': [1, 6], 'eligible_by_order': totals, 'eligible_total': eligible_total}


def check_cycle_formulas():
    errors = []
    for order in range(3, 201):
        cosines = [math.cos(2 * math.pi * index / order) for index in range(order)]
        signless = math.fsum(max(2 * value, 0) ** 2 for value in cosines)
        laplacian = math.fsum(max(-2 * value, 0) ** 2 for value in cosines)
        correction = 1 / math.cos(math.pi / order) - 1
        excess = 0 if order % 2 == 0 else correction * (1 if order % 4 == 3 else -1)
        errors.extend([abs(signless - order - excess), abs(laplacian - order + excess)])
    maximum_error = max(errors)
    assert maximum_error < 1e-10
    return {'orders': [3, 200], 'arithmetic': 'binary64',
            'absolute_tolerance': 1e-10, 'maximum_absolute_error': maximum_error}


def check_degree_certificate():
    checked = 0
    for order in range(1, 7):
        edges = list(itertools.combinations(range(order), 2))
        for mask in range(1, 1 << len(edges)):
            degrees = [0] * order
            for index, (first_vertex, second_vertex) in enumerate(edges):
                if mask & (1 << index):
                    degrees[first_vertex] += 1
                    degrees[second_vertex] += 1
            maximum = max(degrees)
            positive = [degree for degree in degrees if degree]
            degree_factor = sum(degree * (degree - 1) for degree in positive)
            bound = Fraction(maximum - 1, maximum) * degree_factor
            trace = sum((degree - 2) ** 2 + degree for degree in positive)
            defect = sum(Fraction(2 * degree - 4) - Fraction(degree * (degree - 1), maximum)
                         for degree in positive)
            assert trace == bound - defect
            checked += 1
    pendant_clique_degrees = [4, 3, 3, 3, 1]
    pendant_defect = sum(Fraction(2 * degree - 4) - Fraction(degree * (degree - 1), 4)
                        for degree in pendant_clique_degrees)
    assert pendant_defect == Fraction(1, 2)
    return {'orders': [1, 6], 'nonempty_labeled_graphs': checked,
            'arithmetic': 'exact rational', 'pendant_K4_degree_defect': str(pendant_defect)}


def check_sparse_formulas():
    path_errors = []
    for order in range(2, 201):
        value = math.fsum(max(-2 * math.cos(math.pi * index / order), 0) ** 2
                          for index in range(order))
        path_errors.append(abs(value - (order - 2)))
    assert max(path_errors) < 1e-10
    examples = []
    for orders in [[3], [5], [7], [3, 5], [5, 7], [3, 3], [5, 5], [4, 6, 7]]:
        defect = math.fsum((1 if order % 4 == 3 else -1) * (1 / math.cos(math.pi / order) - 1)
                          for order in orders if order % 2)
        signless = math.fsum(max(2 * math.cos(2 * math.pi * index / order), 0) ** 2
                            for order in orders for index in range(order))
        laplacian = math.fsum(max(-2 * math.cos(2 * math.pi * index / order), 0) ** 2
                             for order in orders for index in range(order))
        assert abs(signless - sum(orders) - defect) < 1e-10
        assert abs(laplacian - sum(orders) + defect) < 1e-10
        examples.append({'cycle_orders': orders, 'signless_minus_bound': defect})
    return {'path_orders': [2, 200], 'arithmetic': 'binary64',
            'absolute_tolerance': 1e-10, 'path_maximum_absolute_error': max(path_errors),
            'cycle_union_examples': examples}


def cycle_partitions(total, minimum=3):
    if total == 0:
        yield []
    for first in range(minimum, total + 1):
        for remainder in cycle_partitions(total - first, first):
            yield [first] + remainder


def check_regular_exception():
    exceptions = []
    checked = 0
    for order in range(3, 201):
        eigenvalues = sorted((2 - 2 * math.cos(2 * math.pi * index / order)
                              for index in range(order)), reverse=True)
        if sum(eigenvalues[:2]) > 4 + math.sqrt(2 * order) + 1e-10:
            exceptions.append(order)
        checked += 1
    assert exceptions == [5]
    small_unions = []
    for order in range(3, 21):
        for partition in cycle_partitions(order):
            eigenvalues = sorted((2 - 2 * math.cos(2 * math.pi * index / component)
                                  for component in partition for index in range(component)), reverse=True)
            fails = sum(eigenvalues[:2]) > 4 + math.sqrt(2 * order) + 1e-10
            assert fails == (partition == [5])
            small_unions.append(partition)
    assert 2 ** 2 * 2 < 3 ** 2
    return {'cycle_orders': [3, 200], 'single_cycles_checked': checked,
            'exception_orders': exceptions, 'cycle_union_orders': [3, 20],
            'cycle_unions_checked': len(small_unions), 'arithmetic': 'binary64',
            'absolute_tolerance': 1e-10,
            'order_seven_exact_reduction': '8+4*sqrt(2)<14 follows from 8<9'}


def main():
    triangle = characteristic_polynomial(cycle_matrix(3, True))
    assert triangle == [-4, 9, -6, 1]
    pentagon = characteristic_polynomial(cycle_matrix(5, False))
    assert pentagon == polynomial_product([0, 1], polynomial_product([5, -5, 1], [5, -5, 1]))
    triangle_left = Fraction(4)
    triangle_right = Fraction(1, 2) * 3 * 2
    assert triangle_left > triangle_right
    assert quadratic_product((1, 1), (1, 1)) == (6, 2)
    assert 2 ** 2 * 5 > 4 ** 2
    pentagon_top = (Fraction(5, 2), Fraction(1, 2))
    pentagon_top_square = quadratic_product(pentagon_top, pentagon_top)
    assert (pentagon_top_square[0] - 5 * pentagon_top[0] + 5,
            pentagon_top_square[1] - 5 * pentagon_top[1]) == (0, 0)
    shifted_top = (pentagon_top[0] - 2, pentagon_top[1])
    shifted_square = quadratic_product(shifted_top, shifted_top)
    assert (2 * shifted_square[0], 2 * shifted_square[1]) == (3, 1)
    complete_four = [[3 if row == column else 1 for column in range(4)] for row in range(4)]
    complete_four_polynomial = characteristic_polynomial(complete_four)
    assert complete_four_polynomial == polynomial_product([-6, 1], polynomial_product([-2, 1], polynomial_product([-2, 1], [-2, 1])))
    path_block = [[1, 1, 0], [1, 1, 1], [0, 1, 1]]
    assert characteristic_polynomial(path_block)[0] == 1
    result = {
        'schema_version': 1,
        'triangle': {'characteristic_polynomial_ascending': triangle, 'truncated_sum': 4, 'degree_bound': 3},
        'pentagon': {'laplacian_characteristic_polynomial_ascending': pentagon,
                     'top_two_sum': '5+sqrt(5)', 'conjectured_bound': '4+sqrt(10)',
                     'strict_inequality_reduction': 'sqrt(5)>2, equivalent to 5>4',
                     'truncated_laplacian_sum': '3+sqrt(5)', 'degree_bound': 5},
        'complete_four': {'signless_characteristic_polynomial_ascending': complete_four_polynomial,
                          'truncated_sum': 16, 'degree_bound': 16},
        'induced_path': {'determinant_of_adjacency_plus_identity': -1},
        'minimum_degree_three_trace_checks': check_small_graphs(),
        'cycle_formula_comparisons': check_cycle_formulas(),
        'degree_defect_certificate': check_degree_certificate(),
        'sparse_component_formulas': check_sparse_formulas(),
        'regular_graph_exception': check_regular_exception(),
        'coverage': {'exact': 'Integer characteristic polynomials, rational degree and trace comparisons, and radical sign reduction.',
                     'floating_point': 'Cycle and path trigonometric sums and regular cycle-union comparisons for the stated finite ranges.',
                     'written_proofs': 'All-orders cycle and component formulas, degree-defect certificate, minimum-degree bound, equality classification, regular-graph exception classification, and consequences.'}
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
