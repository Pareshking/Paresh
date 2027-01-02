"""S446: until the Nifty 500's first write (by hand, docs/archive/S446_NIFTY_500/REHEARSAL.md) the nightly copy of the records passes without its file."""
import json

import scripts.track_record_r2_copy as trc


def test_the_nightly_copy_passes_without_it_and_warns_only_for_a_record_that_had_begun(tmp_path, capsys):
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "track_record.json").write_text(json.dumps({"months": {}}))

    class Nothing:
        def resolve_current(self, dataset):
            raise FileNotFoundError(dataset)
    asked = ["data/track_record_500.json", "data/track_record_nano.json"]
    assert trc.run(Nothing(), None, asked, tmp_path) == []
    said = capsys.readouterr().out.splitlines()
    assert said == ["data/track_record_500.json: this record has not begun; nothing to copy.",
                    "::warning::data/track_record_nano.json is not in the checkout; nothing to copy."]
