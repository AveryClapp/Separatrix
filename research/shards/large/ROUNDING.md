# D124 · timestamp rounding near representable limits

Run the installed pandas test body with explicit integer inputs,
without the Hypothesis generator. The property checks multiple
units for each input. Independently call Timestamp.round for the
listed unit and compare with nearest-even integer arithmetic.
An overflow is correct when that integer is outside the timestamp
range. Only failing property inputs appear below.

* pandas 2.3.2 matched nearest-even on 30 inputs. The test body failed on 5.
* pandas 2.3.3 matched nearest-even on 30 inputs. The test body failed on 5.

| Release | Unit | Input ns | Offset ns | Actual ns | Test body |
|:--|:--|--:|--:|--:|:--|
| 2.3.2 | us | -9223372036854775500 | 0 | overflow | unexpected overflow |
| 2.3.2 | ms | 9223372036854500000 | 0 | 9223372036854000000 | expected overflow |
| 2.3.2 | s | 9223372036500000000 | 0 | 9223372036000000000 | expected overflow |
| 2.3.2 | h | -9223371000000000000 | 0 | overflow | unexpected overflow |
| 2.3.2 | D | -9223329600000000000 | 0 | overflow | unexpected overflow |
| 2.3.3 | us | -9223372036854775500 | 0 | overflow | unexpected overflow |
| 2.3.3 | ms | 9223372036854500000 | 0 | 9223372036854000000 | expected overflow |
| 2.3.3 | s | 9223372036500000000 | 0 | 9223372036000000000 | expected overflow |
| 2.3.3 | h | -9223371000000000000 | 0 | overflow | unexpected overflow |
| 2.3.3 | D | -9223329600000000000 | 0 | overflow | unexpected overflow |
