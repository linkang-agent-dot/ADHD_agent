"""Deterministic mean-cost path replay. NOT optimal; NOT a statistical CI.

Reads one repo snapshot; does not edit config.
Without --output, emits JSON to stdout only.
Assumes seven UTC days, zero initial shovel stock, no tools/hints/map use,
no non-dig BP score, puzzle40 on D7, one capped hang-up claim per day.
Related BP/achievement/recharge/daily activities must be rebound/deployed.
Expected-cost fractional digs are diagnostics, not executable click counts.
"""
import argparse
import os
import collections
import csv
import hashlib
import json
import io
import subprocess
import sys
from pathlib import Path

SHOVEL = "8501001"
EPS = 1e-8


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def git(repo, *args):
    r = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True, encoding="utf-8", errors="replace"
    )
    return r.stdout.strip() if r.returncode == 0 else None


class Inputs:
    def __init__(self, repo):
        self.repo = Path(repo).resolve()
        self.tsv = self.repo / "gdconfig" / "tsv"
        if not self.tsv.is_dir():
            self.tsv = self.repo / "tsv"
        require(self.tsv.is_dir(), "repo must contain gdconfig/tsv or tsv")
        require(
            not str(self.tsv).lower().startswith("c:\\x3\\gdconfig"),
            "obsolete config repo is forbidden"
        )
        self.hashes = {}
        self.cache = {}
        self.reward = collections.defaultdict(list)
        for r in self.read("Reward__Reward.tsv"):
            self.reward[r["RewardID"]].append(r)
        self.price = {
            r["Id"]: r for r in self.read("Pack__PackPrice.tsv", "Id")
        }
        self.pack = {r["ID"]: r for r in self.read("Pack__Pack.tsv")}
        self.ao = {r["ID"]: r for r in self.read("ActvOnline__ActvOnline.tsv")}
        chains = {r["ID"]: r for r in self.read("Pack__ChainPack.tsv")}
        require(self.ao["108502"]["ChainPackID"] == "859", "parent chain changed")
        self.chain = chains["859"]["PackList"].split("|")
        self.limits = {
            pid: int(self.pack[pid]["BuyCount"] or 0) for pid in self.chain
        }
        require(all(n > 0 for n in self.limits.values()), "unbounded chain tier")

        achievement = next(
            r for r in self.read("Pack__AchievePack.tsv") if r["ID"] == "121"
        )
        pids = achievement["PackList"].split("|")
        gates = achievement["UnlockParameterList"].split("|")
        types = achievement["UnlockTypeList"].split("|")
        require(len(pids) == len(gates) == len(types), "achievement list mismatch")
        require(set(types) == {"3"}, "achievement unlock semantics changed")
        self.achievement = dict(zip(pids, map(int, gates)))
        self.achievement_source = achievement
        self.recharge = sorted(
            [r for r in self.read("ActvTask__ActvTask.tsv")
             if r["ContentID"] == os.environ.get("SIREN_RECHARGE_CONTENT", "8503")],
            key=lambda r: int(r["Count"])
        )

        bp = next(
            r for r in self.read("ActvBattlePassScore__BattlePassScore.tsv")
            if r["ID"] == os.environ.get("SIREN_BP_ID", "2263")
        )
        self.bp = sorted(
            [r for r in self.read("ActvBattlePassScore__BattlePassScoreReward.tsv")
             if r["Group"] == bp["RewardGroup"]],
            key=lambda r: int(r["Level"])
        )
        total = 0
        self.bp_thresholds = []
        for r in self.bp:
            total += int(r["Count"])
            self.bp_thresholds.append(total)
        task = next(
            r for r in self.read("ActvScore__ActvScoreTask.tsv")
            if r["ID"] == "2217"
        )
        require(
            task["TaskType"] == "440" and task["Parameter1"] == SHOVEL,
            "BP shovel score task changed"
        )
        self.bp_per_shovel = int(task["Score"])

        daily = next(
            r for r in self.read("ActvKVKTask__ActvKvkTask.tsv")
            if r["ID"] == os.environ.get("SIREN_DAILY_KVK_ID", "114")
        )
        require(
            daily["Group"] == os.environ.get("SIREN_DAILY_GROUP", "3906") and daily["TaskType"] == "901"
            and daily["Count"] == "1",
            "daily task changed"
        )
        self.daily_price = int(self.price[daily["Parameter1"]]["Dollar"])
        self.daily_reward = self.shovels(daily["Reward"])

        main = next(
            r for r in self.read("ActvDigKeys__ActvDigKeys.tsv")
            if r["ID"] == "8501"
        )
        require(main["CostItem"] == SHOVEL, "cost item changed")
        self.hangup_cap = int(main["HangUpMaxMinutes"])
        self.hangup = self.read("ActvDigKeys__ActvDigKeysHangUp.tsv")
        exchange = self.read("ActvExchange__ActvExchange.tsv")
        self.exchange = [
            r for r in exchange
            if r["ContentID"] == "8501" and r["ChangeItem"] == SHOVEL
        ]
        require(
            all(r["NeedItem"] == main["HangUpCoinItem"]
                and int(r["Limit"]) > 0 for r in self.exchange),
            "exchange assumptions changed"
        )
        self.exchange.sort(
            key=lambda r: int(r["NeedItemNum"]) / int(r["ChangeItemNum"])
        )

        voyage = next(
            r for r in self.read("ActvVoyage__ActvVoyage.tsv")
            if r["ID"] == "8501"
        )
        step = int(voyage["PiggyBankTriggerStep"])
        self.bank_gates = {}
        for suffix in ["", "2", "3"]:
            pid = voyage["PiggyBankPackID" + suffix]
            need = int(
                voyage.get("PiggyBankNeedCount" + suffix)
                or voyage["PiggyBankNeedCount"]
            )
            self.bank_gates[pid] = step * need

        self.levels = self.read("ActvDigKeys__ActvDigKeysLevel.tsv")
        self.treasure = {
            r["ID"]: [tuple(map(int, x.split(",")))
                      for x in r["Shape"].split(";")]
            for r in self.read("ActvDigKeys__ActvDigKeysTreasure.tsv")
        }
        self.main_levels = sorted(
            [r for r in self.levels if r["LevelType"] == "1"],
            key=lambda r: int(r["Level"])
        )
        require(len(self.main_levels) == 100, "expected exactly 100 main levels")

    def read(self, name, key="ID"):
        if name not in self.cache:
            raw = (self.tsv / name).read_bytes()
            self.hashes[name] = hashlib.sha256(raw).hexdigest()
            a = list(csv.reader(
                io.StringIO(raw.decode("utf-8-sig"), newline=""), delimiter="\t"
            ))
            h = next(i for i, r in enumerate(a) if r and r[0] == key)
            self.cache[name] = [
                dict(zip(a[h], r)) for r in a[h + 1:]
                if r and r[0].isdigit()
            ]
        return self.cache[name]

    def shovels(self, rid):
        total = 0.
        for r in self.reward.get(rid, []):
            if r["ItemID"] != SHOVEL:
                continue
            lo = float(r["MinNum"] or 0)
            hi = float(r.get("MaxNum") or r["MinNum"] or 0)
            require(lo == hi, "random shovel quantity needs an explicit model")
            require(
                r.get("DropType") == "1" and r.get("DropPara") == "10000",
                "non-guaranteed shovel drop needs an explicit model"
            )
            total += lo
        return total

    def pack_values(self, pid):
        r = self.pack[pid]
        price = self.price.get(r["Price"], {})
        return (
            int(price.get("Dollar") or 0),
            int(price.get("Points") or 0),
            self.shovels(r["Content"])
        )

    def events(self, endpoint):
        by_id = {r["ID"]: r for r in self.levels}
        windows, previous_end = {}, 0
        for r in self.main_levels:
            if not r["RewardWindow"]:
                continue
            end, candidates = json.loads(r["RewardWindow"])
            start = int(r["Level"])
            require(start > previous_end, "overlapping reward windows unsupported")
            previous_end = end
            weight = sum(max(1, x[1]) for x in candidates)
            cost = entry = completion = 0.
            for bid, w in candidates:
                bonus = by_id[str(bid)]
                q = max(1, w) / weight
                pool = json.loads(bonus["TreasurePool"])
                tw = sum(max(1, e[4]) for e in pool)
                for e in pool:
                    shape = self.treasure[str(e[0])]
                    h = max(x[0] for x in shape) - min(x[0] for x in shape) + 1
                    v = max(x[1] for x in shape) - min(x[1] for x in shape) + 1
                    n = max(h, v) ** 2 if e[2] else h * v
                    k = len(shape)
                    cost += (
                        q * max(1, e[4]) / tw * k * (n + 1) / (k + 1)
                        * int(bonus["CostNum"])
                    )
                entry += q * self.shovels(bonus["FreeRewardID"])
                completion += q * self.shovels(bonus["RewardID"])
            trigger = start if endpoint == "early" else end
            windows[trigger] = (cost, entry, completion, start, end)

        events = []
        for r in self.main_levels:
            lv = int(r["Level"])
            n = (
                int(r["BoardRows"]) * int(r["BoardCols"])
                - len(json.loads(r["BlockedCells"] or "[]"))
            )
            pool = json.loads(r["TreasurePool"] or "[]")
            k = sum(
                len(self.treasure[str(e[0])]) * int(e[1] or 1) for e in pool
            )
            require(0 <= k <= n, "invalid main-board target count")
            cost = (k * (n + 1) / (k + 1) if k else 0) * int(r["CostNum"])
            events.append({
                "kind": "main", "level": lv, "cost": cost,
                "reward": self.shovels(r["RewardID"])
            })
            if lv in windows:
                cost, entry, completion, start, end = windows[lv]
                events.append({
                    "kind": "entry", "level": lv, "cost": 0, "reward": entry
                })
                events.append({
                    "kind": "bonus", "level": lv,
                    "cost": cost, "reward": completion
                })
        return events


def fixed_path(budget, paid_bp):
    if budget == 0:
        return [[] for _ in range(7)]
    if paid_bp:
        d1 = [
            "208562", "208511", "208501", "208512", "208513", "208502",
            "208514", "208503", "208531", "208517"
        ]
        if budget == 400:
            d1 += ["208519", "208520"]
        d1 += ["208515", "208504"]
    else:
        d1 = [
            "208501", "208502", "208511", "208512", "208513", "208503",
            "208514", "208531", "208517", "208515"
        ]
        if budget == 400:
            d1 += ["208519", "208520"]
        d1 += ["208504", "208505"]
    return [d1, ["208501", "208502"]] + [[] for _ in range(5)]


class Replay:
    def __init__(self, inp, budget, paid_bp, endpoint, puzzle, hangup_mode):
        self.i, self.budget, self.paid_bp = inp, budget, paid_bp
        self.endpoint, self.puzzle, self.hangup_mode = endpoint, puzzle, hangup_mode
        self.events = inp.events(endpoint)
        self.idx, self.debt = 0, self.events[0]["cost"]
        self.balance = self.score = self.pig = self.energy = 0.
        self.spent = self.points = self.level = self.bp_claimed = 0
        self.super = False
        self.sources = collections.Counter()
        self.purchases = collections.Counter()
        self.bank_day = {}
        self.recharge_claimed = set()
        self.exchanged = collections.Counter()
        self.logs, self.days, self.warnings = [], [], []
        self.day = 1
        self.daily_claimed = False
        self.chain_index = 0
        self.chain_counts = collections.Counter()
        self.max_residual = 0.

    def grant(self, n, source):
        self.balance += n
        self.sources[source] += n

    def advance(self):
        for _ in range(10000):
            if self.idx >= len(self.events):
                return
            use = min(self.balance, self.debt)
            self.balance -= use
            self.debt -= use
            self.score += use
            self.pig += use
            while (
                self.bp_claimed < len(self.i.bp_thresholds)
                and self.score * self.i.bp_per_shovel + EPS
                >= self.i.bp_thresholds[self.bp_claimed]
            ):
                r = self.i.bp[self.bp_claimed]
                self.bp_claimed += 1
                self.grant(
                    self.i.shovels(r["FreeReward"]) * (2 if self.super else 1)
                    + (self.i.shovels(r["SuperReward"]) if self.super else 0),
                    "bp"
                )
            if self.debt <= EPS:
                e = self.events[self.idx]
                if e["kind"] == "main":
                    self.level = e["level"]
                self.grant(e["reward"], "level")
                self.idx += 1
                if self.idx < len(self.events):
                    self.debt = self.events[self.idx]["cost"]
            elif self.balance <= EPS:
                return
        raise AssertionError("advance did not converge")

    def claim_chain_free(self):
        while self.chain_index < len(self.i.chain):
            pid = self.i.chain[self.chain_index]
            cents, _, n = self.i.pack_values(pid)
            if cents:
                break
            count = self.i.limits[pid]
            self.grant(n * count, "chainfree")
            self.chain_counts[pid] += count
            self.chain_index += 1
        self.advance()

    def buy(self, pid):
        cents, points, n = self.i.pack_values(pid)
        require(cents > 0, "paid path contains a free/unknown tier: " + pid)
        require(self.spent + cents <= self.budget * 100, "budget exceeded")
        before_level, before_pig = self.level, self.pig

        if pid in self.i.achievement:
            require(
                self.level >= self.i.achievement[pid],
                f"{pid} locked: completed {self.level}, "
                f"needs {self.i.achievement[pid]}"
            )
            require(self.purchases[pid] == 0, "achievement bought twice")

        if pid in self.i.bank_gates:
            require(
                self.pig + EPS >= self.i.bank_gates[pid],
                "bank progress locked"
            )
            require(self.bank_day.get(pid) != self.day, "bank same UTC day")
            self.bank_day[pid] = self.day
            self.pig = 0

        if pid in self.i.chain:
            require(
                self.chain_index < len(self.i.chain)
                and self.i.chain[self.chain_index] == pid,
                "chain prefix gate violation: " + pid
            )
            require(
                self.chain_counts[pid] < self.i.limits[pid], "chain buy limit"
            )
            self.chain_counts[pid] += 1
            if self.chain_counts[pid] == self.i.limits[pid]:
                self.chain_index += 1
        elif pid not in self.i.bank_gates:
            limit = int(self.i.pack[pid]["BuyCount"] or 0)
            require(
                limit == 0 or self.purchases[pid] < limit, "pack buy limit"
            )

        self.purchases[pid] += 1
        self.spent += cents
        self.points += points
        if pid == "208562":
            require(
                self.bp_claimed == 0,
                "late super upgrade/double backfill is outside fixed paths"
            )
            self.super = True
        self.grant(n, "pack")

        if cents >= self.i.daily_price and not self.daily_claimed:
            self.daily_claimed = True
            self.grant(self.i.daily_reward, "daily")
        for r in self.i.recharge:
            if (
                r["ID"] not in self.recharge_claimed
                and self.points >= int(r["Count"])
            ):
                self.recharge_claimed.add(r["ID"])
                self.grant(self.i.shovels(r["Reward"]), "recharge")

        self.claim_chain_free()
        self.advance()
        self.logs.append({
            "day": self.day, "pack": pid,
            "before_completed_main": before_level,
            "before_piggy_spent_shovels": before_pig,
            "spent_cents": self.spent, "points": self.points,
            "after_completed_main": self.level,
            "after_consumed_shovels_proxy": self.score
        })

    def claim_hangup(self):
        if self.hangup_mode == "off":
            return

        # Legacy reproduces the original proxy: rate at completed main.
        # Current uses the actual next-main bracket; bonus claims deferred.
        if self.hangup_mode == "legacy-completed-main":
            current = max(1, self.level)
        elif self.idx < len(self.events):
            e = self.events[self.idx]
            if e["kind"] != "main":
                self.warnings.append({
                    "day": self.day,
                    "hangup": "deferred while on reward board"
                })
                return
            current = e["level"]
        else:
            self.warnings.append({
                "day": self.day, "hangup": "cycle unsupported"
            })
            return

        cfg = next(
            (r for r in self.i.hangup
             if int(r["LevelMin"]) <= current <= int(r["LevelMax"])),
            None
        )
        require(cfg is not None, "no hangup bracket")
        self.energy += self.i.hangup_cap * int(cfg["CoinPerMin"])

        for r in self.i.exchange:
            price, qty, cap = map(
                int, (r["NeedItemNum"], r["ChangeItemNum"], r["Limit"])
            )
            count = min(
                int(self.energy // price),
                cap - self.exchanged[r["ID"]]
            )
            if count > 0:
                self.energy -= count * price
                self.exchanged[r["ID"]] += count
                self.grant(count * qty, "exchange")
        self.advance()

    def check_balance(self):
        residual = sum(self.sources.values()) - self.score - self.balance
        self.max_residual = max(self.max_residual, abs(residual))
        require(abs(residual) < 1e-6, "shovel conservation failed")
        require(self.balance >= -EPS, "negative shovel inventory")

    def run(self):
        self.advance()  # L1 is free; its completion reward is not prepaid.
        initial_sources = dict(self.sources)
        path = fixed_path(self.budget, self.paid_bp)

        for day, purchases in enumerate(path, 1):
            self.day = day
            before_sources = self.sources.copy()
            before_score, before_spent = self.score, self.spent
            before_level = self.level
            self.daily_claimed = False
            self.chain_index = 0
            self.chain_counts.clear()
            self.claim_chain_free()

            for pid in purchases:
                self.buy(pid)
            if day == 7 and self.puzzle:
                self.grant(40, "puzzle")
                self.advance()

            self.claim_hangup()
            self.check_balance()
            delta = {
                k: self.sources[k] - before_sources[k]
                for k in self.sources
                if abs(self.sources[k] - before_sources[k]) > EPS
            }
            self.days.append({
                "day": day,
                "spent_usd": (self.spent - before_spent) / 100,
                "total_spent_usd": self.spent / 100,
                "source_shovels": delta,
                "consumed_shovels_proxy": self.score - before_score,
                "total_consumed_shovels_proxy": self.score,
                "completed_main_before": before_level,
                "completed_main_after": self.level,
                "remaining_shovels": self.balance,
                "bp_claimed_levels": self.bp_claimed,
                "recharge_points": self.points,
                "remaining_energy": self.energy
            })

        return {
            "status": "CONDITIONAL_MEAN_PROXY_NOT_RELEASED",
            "budget_usd": self.budget,
            "paid_bp": self.paid_bp,
            "reward_window_endpoint": self.endpoint,
            "puzzle40_d7": self.puzzle,
            "hangup_mode": self.hangup_mode,
            "spent_usd": self.spent / 100,
            "recharge_points": self.points,
            "consumed_shovels_proxy": self.score,
            "completed_main_level_proxy": self.level,
            "remaining_shovels": self.balance,
            "sources": dict(self.sources),
            "initial_sources_before_day1": initial_sources,
            "fixed_paths": path,
            "purchase_checks": self.logs,
            "daily_ledger": self.days,
            "warnings": self.warnings,
            "max_conservation_residual": self.max_residual
        }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True)
    parser.add_argument(
        "--output", help="Optional JSON file; omitted = stdout only"
    )
    parser.add_argument(
        "--hangup-mode",
        choices=["current", "legacy-completed-main", "off"],
        default="current"
    )
    args = parser.parse_args(argv)
    inp = Inputs(args.repo)
    report = {
        "status": "PARTIAL_DESIGN_CONDITIONAL_PROXY_NOT_RELEASED",
        "not_optimal": True,
        "not_statistical_confidence_interval": True,
        "repo": str(inp.repo),
        "tsv": str(inp.tsv),
        "git_head_before": git(inp.repo, "rev-parse", "HEAD"),
        "assumptions": [
            "7 UTC days; zero initial shovel stock; L1 completed for free",
            "Fixed routes; no global purchase optimizer",
            "No tools/hints/map use or non-dig BP task score",
            "Main boards use K(N+1)/(K+1) mean random-search cost",
            "Bonus boards use weighted mean costs; endpoints are timing scenarios",
            "Fractional mean-cost digs differ from real discrete clicks",
            "Recharge%s, BP%s and daily%s assumed active this period" % (os.environ.get("SIREN_RECHARGE_CONTENT", "8503"), os.environ.get("SIREN_BP_ID", "2263"), os.environ.get("SIREN_DAILY_GROUP", "3906")),
            "Achievement121 assumed rebound/deployed for108502",
            "All listed paid packs assumed eligible in final festival whitelist",
            "Puzzle40 onD7 only when that completion scenario is enabled",
            "One full capped hangup claim/day; exchange counts per activity",
            "No initial stock, gem-to-shovel conversion or other festival supplies",
            "Binding/window/whitelist assumptions require separate evidence"
        ],
        "actual_achievement_trigger":
            inp.achievement_source["TriggerParameter"],
        "actual_recharge_whitelist":
            inp.ao[os.environ.get("SIREN_RECHARGE_AO", "101040")]["RechargePointPackWhitelist"],
        "models": [],
        "failures": []
    }

    for budget in [0, 200, 400]:
        for paid_bp in ([False] if budget == 0 else [False, True]):
            for puzzle in [False, True]:
                for endpoint in ["early", "late"]:
                    try:
                        model = Replay(
                            inp, budget, paid_bp, endpoint,
                            puzzle, args.hangup_mode
                        )
                        report["models"].append(model.run())
                    except AssertionError as exc:
                        report["failures"].append({
                            "budget": budget,
                            "paid_bp": paid_bp,
                            "puzzle": puzzle,
                            "endpoint": endpoint,
                            "error": str(exc)
                        })

    report["source_sha256"] = inp.hashes
    report["git_head_after"] = git(inp.repo, "rev-parse", "HEAD")
    changed = []
    for name, expected in inp.hashes.items():
        actual = hashlib.sha256((inp.tsv / name).read_bytes()).hexdigest()
        if actual != expected:
            changed.append(name)
    report["source_changed_during_run"] = changed
    if changed or report["git_head_before"] != report["git_head_after"]:
        report["failures"].append({
            "error": "source changed during replay"
        })

    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        destination = Path(args.output).resolve()
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 1 if report["failures"] else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
