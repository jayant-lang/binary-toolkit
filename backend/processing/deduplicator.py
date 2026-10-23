"""
Itinerary Matching & Deduplication Engine
Implements PRD FR-2.3:
Matches identical itineraries across multiple sources and selects the lowest
publicly available quote including mandatory baggage allowance for the headline index.
"""

from typing import List, Dict, Any

class ItineraryDeduplicator:
    @staticmethod
    def get_matching_key(quote: Dict[str, Any]) -> str:
        """
        PRD Matching Key: (route_id, direction, flight_no, cabin, fare_brand, dep_date, advance_horizon)
        """
        return (
            f"{quote.get('route_id')}|"
            f"{quote.get('direction', 'OUTBOUND')}|"
            f"{quote.get('flight_no')}|"
            f"{quote.get('cabin', 'ECONOMY')}|"
            f"{quote.get('fare_brand', 'SAVER')}|"
            f"{quote.get('dep_date')}|"
            f"{quote.get('advance_horizon')}"
        )

    @staticmethod
    def deduplicate_quotes(quotes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Groups quotes by itinerary matching key.
        Selects the lowest publicly available quote including mandatory baggage,
        prioritizing airline-direct if prices are identical.
        """
        buckets: Dict[str, List[Dict[str, Any]]] = {}

        for q in quotes:
            key = ItineraryDeduplicator.get_matching_key(q)
            if key not in buckets:
                buckets[key] = []
            buckets[key].append(q)

        deduplicated = []
        for key, matches in buckets.items():
            if len(matches) == 1:
                deduplicated.append(matches[0])
            else:
                # Sort by total fare ascending, then prioritize airline_direct sources
                def sort_key(item):
                    is_direct = 0 if "DIRECT" in item.get("source_id", "") else 1
                    return (item.get("total_fare_inr", float("inf")), is_direct)

                sorted_matches = sorted(matches, key=sort_key)
                best_quote = sorted_matches[0]
                deduplicated.append(best_quote)

        return deduplicated
