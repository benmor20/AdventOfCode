import heapq
import itertools
from collections import deque
from typing import Callable, Iterable, Container, Hashable

import numpy as np


COMPLEX_DIRECTIONS = (1, -1, 1j, -1j)


def complex_neighbor_gen(free_spaces: set[complex]) -> Callable[[complex], Iterable[tuple[complex, float]]]:
    return lambda s: ((s + d, 1.) for d in COMPLEX_DIRECTIONS if s + d in free_spaces)


def complex_manhattan_dist(goal: complex) -> Callable[[complex], float]:
    return lambda s: abs(s.real - goal.real) + abs(s.imag - goal.imag)


def complex_dist(goal: complex) -> Callable[[complex], float]:
    return lambda s: ((diff := s - goal).real ** 2 + diff.imag ** 2) ** 0.5


class Searcher[STATE: Hashable]:
    _GOAL_T = STATE | set[STATE] | Callable[[STATE], bool]
    _NEIGHBOR_T = Callable[[STATE], Iterable[tuple[STATE, float]]]
    _RETURN_T = tuple[float, list[STATE]] | None
    _HEURISTIC_T = Callable[[STATE], float]

    def _simplify_goal(self, goal: _GOAL_T) -> Callable[[STATE], bool]:
        if isinstance(goal, set):
            return lambda s: s in goal
        return goal if isinstance(goal, Callable) else lambda s: s == goal

    def _get_result(self, costs: dict[STATE, float], parents: dict[STATE, STATE | None], final: STATE) -> _RETURN_T:
        if final is None:
            return None
        rev_path = []
        back = final
        while back is not None:
            rev_path.append(back)
            back = parents[back]
        return costs[final], rev_path[::-1]

    def bfs(self, start: STATE, goal: _GOAL_T, neighbor_gen: _NEIGHBOR_T) -> _RETURN_T:
        """
        Perform breadth-first search on an abstract map

        Args:
            start: the state to start the search from
            goal: the state(s) to end the search at
                if STATE: the state to end the search at
                if set[STATE]: the set of states to end the search at
                if Callable[[STATE], bool]: a predicate which defines the states to end the search at
            neighbor_gen: generator for the neighbors and corresponding osts of a given state
        """
        goal = self._simplify_goal(goal)
        queue = deque()
        queue.append(start)
        costs = {start: 0}
        parents = {start: None}
        while len(queue) > 0:
            current = queue.popleft()
            if goal(current):
                return self._get_result(costs, parents, current)
            for neighbor, cost in neighbor_gen(current):
                if neighbor in costs:
                    continue
                costs[neighbor] = costs[current] + cost
                parents[neighbor] = current
                queue.append(neighbor)
        return None

    def dfs(self, start: STATE, goal: _GOAL_T, neighbor_gen: _NEIGHBOR_T) -> _RETURN_T:
        """
        Perform depth-first search on an abstract map

        Args:
            start: the state to start the search from
            goal: the state(s) to end the search at
                if STATE: the state to end the search at
                if set[STATE]: the set of states to end the search at
                if Callable[[STATE], bool]: a predicate which defines the states to end the search at
            neighbor_gen: generator for the neighbors and corresponding osts of a given state
        """
        goal = self._simplify_goal(goal)
        queue = []
        queue.append(start)
        costs = {start: 0}
        parents = {start: None}
        while len(queue) > 0:
            current = queue.pop()
            if goal(current):
                return self._get_result(costs, parents, current)
            for neighbor, cost in neighbor_gen(current):
                if neighbor in costs:
                    continue
                costs[neighbor] = costs[current] + cost
                parents[neighbor] = current
                queue.append(neighbor)
        return None

    def astar(self, start: STATE, goal: _GOAL_T, neighbor_gen: _NEIGHBOR_T, heuristic_func: _HEURISTIC_T) -> _RETURN_T:
        """
        Perform A* search on an abstract map

        Args:
            start: the state to start the search from
            goal: the state(s) to end the search at
                if STATE: the state to end the search at
                if set[STATE]: the set of states to end the search at
                if Callable[[STATE], bool]: a predicate which defines the states to end the search at
            neighbor_gen: generator for the neighbors and corresponding costs of a given state
            heuristic_func: function to calculate the heuristic for a given state
        """
        goal = self._simplify_goal(goal)
        heap = []
        costs = {start: 0}
        heuristics = {start: heuristic_func(start)}
        parents = {start: None}
        counter = itertools.count()
        heapq.heappush(heap, (heuristics[start], next(counter), 0, start))
        while len(heap) > 0:
            _, _, g, current = heapq.heappop(heap)
            if g > costs[current]:
                continue
            if goal(current):
                return self._get_result(costs, parents, current)
            for neighbor, cost in neighbor_gen(current):
                new_cost = cost + costs[current]
                if neighbor in costs and new_cost >= costs[neighbor]:
                    continue
                costs[neighbor] = new_cost
                parents[neighbor] = current
                if neighbor not in heuristics:
                    heuristics[neighbor] = heuristic_func(neighbor)
                heapq.heappush(heap, (new_cost + heuristics[neighbor], next(counter), new_cost, neighbor))
        return None

    def astar_cost(self, start: STATE, goal: _GOAL_T, neighbor_gen: _NEIGHBOR_T, heuristic_func: _HEURISTIC_T) -> float | None:
        """
        Perform A* search on an abstract map and return the cost

        Args:
            start: the state to start the search from
            goal: the state(s) to end the search at
                if STATE: the state to end the search at
                if set[STATE]: the set of states to end the search at
                if Callable[[STATE], bool]: a predicate which defines the states to end the search at
            neighbor_gen: generator for the neighbors and corresponding costs of a given state
            heuristic_func: function to calculate the heuristic for a given state
        """
        astar = self.astar(start, goal, neighbor_gen, heuristic_func)
        return None if astar is None else astar[0]

    def astar_path(self, start: STATE, goal: _GOAL_T, neighbor_gen: _NEIGHBOR_T, heuristic_func: _HEURISTIC_T) -> float | None:
        """
        Perform A* search on an abstract map and return the path

        Args:
            start: the state to start the search from
            goal: the state(s) to end the search at
                if STATE: the state to end the search at
                if set[STATE]: the set of states to end the search at
                if Callable[[STATE], bool]: a predicate which defines the states to end the search at
            neighbor_gen: generator for the neighbors and corresponding costs of a given state
            heuristic_func: function to calculate the heuristic for a given state
        """
        astar = self.astar(start, goal, neighbor_gen, heuristic_func)
        return None if astar is None else astar[1]
