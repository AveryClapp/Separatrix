"""D22 paired execution on unmodified upstream wheel tests."""

import json
import os
import platform
import subprocess
import sys
import sysconfig
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from separatrix.sharding import schedule

FILES = {
    "numpy": ["_core/tests/test_multiarray.py", "_core/tests/test_numeric.py"],
    "scipy": ["signal/tests/test_filter_design.py", "signal/tests/test_signaltools.py"],
}
FFT_PANEL = ("scipy", ["fft/tests/test_basic.py", "fft/tests/test_real_transforms.py"])
NDIMAGE_PANEL = (
    "scipy",
    [f"ndimage/tests/test_{n}.py" for n in ("filters", "interpolation", "morphology")],
)
GROUPBY_PANEL = (
    "pandas",
    [
        f"tests/groupby/test_{name}.py"
        for name in [
            "apply",
            "categorical",
            "counting",
            "cumulative",
            "filters",
            "groupby_dropna",
            "grouping",
            "indexing",
            "missing",
            "numeric_only",
            "reductions",
            "groupby_subclass",
        ]
    ],
)
DATETIME_PANEL = (
    "pandas",
    [
        "tests/arrays/datetimes/test_constructors.py",
        "tests/arrays/datetimes/test_cumulative.py",
        "tests/arrays/datetimes/test_reductions.py",
        "tests/indexes/datetimes/test_arithmetic.py",
        "tests/indexes/datetimes/test_constructors.py",
        "tests/indexes/datetimes/test_date_range.py",
        "tests/indexes/datetimes/test_datetime.py",
        "tests/indexes/datetimes/test_formats.py",
        "tests/indexes/datetimes/test_freq_attr.py",
        "tests/indexes/datetimes/test_indexing.py",
        "tests/indexes/datetimes/test_iter.py",
        "tests/indexes/datetimes/test_join.py",
        "tests/indexes/datetimes/test_npfuncs.py",
        "tests/indexes/datetimes/test_ops.py",
        "tests/indexes/datetimes/test_partial_slicing.py",
        "tests/indexes/datetimes/test_pickle.py",
        "tests/indexes/datetimes/test_reindex.py",
        "tests/indexes/datetimes/test_scalar_compat.py",
        "tests/indexes/datetimes/test_setops.py",
        "tests/indexes/datetimes/test_timezones.py",
        "tests/scalar/timestamp/test_arithmetic.py",
        "tests/scalar/timestamp/test_comparisons.py",
        "tests/scalar/timestamp/test_constructors.py",
        "tests/scalar/timestamp/test_formats.py",
        "tests/scalar/timestamp/test_timestamp.py",
        "tests/scalar/timestamp/test_timezones.py",
    ],
)
SERIES_PANEL = (
    "pandas",
    [
        f"tests/series/methods/test_{name}.py"
        for name in [
            "align",
            "astype",
            "clip",
            "compare",
            "convert_dtypes",
            "describe",
            "diff",
            "drop",
            "dropna",
            "fillna",
            "interpolate",
            "isin",
            "map",
            "nlargest",
            "quantile",
            "rank",
            "reindex",
            "replace",
            "sort_index",
            "sort_values",
        ]
    ],
)
ARRAY_PANEL = (
    "pandas",
    [
        f"tests/{folder}/test_{name}.py"
        for folder, names in [
            [
                "arrays/boolean",
                "arithmetic astype comparison construction function indexing logical ops reduction repr",
            ],
            [
                "arrays/categorical",
                "algos analytics api astype constructors dtypes indexing map missing operators replace repr sorting subclass take warnings",
            ],
            [
                "arrays/floating",
                "arithmetic astype comparison concat construction contains function repr to_numpy",
            ],
            [
                "arrays/integer",
                "arithmetic comparison concat construction dtypes function indexing reduction repr",
            ],
            ["arrays/interval", "astype formats interval overlaps"],
            ["arrays/masked", "arithmetic function indexing"],
            [
                "arrays/sparse",
                "accessor arithmetics array astype combine_concat constructors dtype indexing libsparse reductions unary",
            ],
        ]
        for name in names.split()
    ],
)
EXTENSION_PANEL = (
    "pandas",
    [
        "tests/extension/array_with_attr/test_array_with_attr.py",
        "tests/extension/decimal/test_decimal.py",
        "tests/extension/json/test_json.py",
        "tests/extension/list/test_list.py",
        "tests/extension/test_categorical.py",
        "tests/extension/test_common.py",
        "tests/extension/test_datetime.py",
        "tests/extension/test_extension.py",
        "tests/extension/test_interval.py",
        "tests/extension/test_masked.py",
        "tests/extension/test_numpy.py",
        "tests/extension/test_period.py",
        "tests/extension/test_sparse.py",
        "tests/extension/test_string.py",
    ],
)
CONTAINER_PANEL = (
    "pandas",
    [
        "tests/frame/indexing/test_coercion.py",
        "tests/frame/indexing/test_delitem.py",
        "tests/frame/indexing/test_get.py",
        "tests/frame/indexing/test_get_value.py",
        "tests/frame/indexing/test_getitem.py",
        "tests/frame/indexing/test_indexing.py",
        "tests/frame/indexing/test_insert.py",
        "tests/frame/indexing/test_mask.py",
        "tests/frame/indexing/test_set_value.py",
        "tests/frame/indexing/test_setitem.py",
        "tests/frame/indexing/test_take.py",
        "tests/frame/indexing/test_xs.py",
        "tests/frame/test_alter_axes.py",
        "tests/frame/test_api.py",
        "tests/frame/test_arithmetic.py",
        "tests/frame/test_block_internals.py",
        "tests/frame/test_constructors.py",
        "tests/frame/test_cumulative.py",
        "tests/frame/test_iteration.py",
        "tests/frame/test_logical_ops.py",
        "tests/frame/test_nonunique_indexes.py",
        "tests/frame/test_npfuncs.py",
        "tests/frame/test_reductions.py",
        "tests/frame/test_stack_unstack.py",
        "tests/frame/test_subclass.py",
        "tests/frame/test_ufunc.py",
        "tests/frame/test_unary.py",
        "tests/frame/test_validate.py",
        "tests/series/indexing/test_datetime.py",
        "tests/series/indexing/test_delitem.py",
        "tests/series/indexing/test_get.py",
        "tests/series/indexing/test_getitem.py",
        "tests/series/indexing/test_indexing.py",
        "tests/series/indexing/test_mask.py",
        "tests/series/indexing/test_set_value.py",
        "tests/series/indexing/test_setitem.py",
        "tests/series/indexing/test_take.py",
        "tests/series/indexing/test_where.py",
        "tests/series/indexing/test_xs.py",
        "tests/series/test_api.py",
        "tests/series/test_arithmetic.py",
        "tests/series/test_constructors.py",
        "tests/series/test_cumulative.py",
        "tests/series/test_formats.py",
        "tests/series/test_iteration.py",
        "tests/series/test_logical_ops.py",
        "tests/series/test_missing.py",
        "tests/series/test_npfuncs.py",
        "tests/series/test_reductions.py",
        "tests/series/test_subclass.py",
        "tests/series/test_ufunc.py",
        "tests/series/test_unary.py",
        "tests/series/test_validate.py",
    ],
)
AGGREGATE_PANEL = (
    "pandas",
    [
        "tests/groupby/aggregate/test_aggregate.py",
        "tests/groupby/aggregate/test_cython.py",
        "tests/groupby/aggregate/test_other.py",
        "tests/groupby/methods/test_corrwith.py",
        "tests/groupby/methods/test_describe.py",
        "tests/groupby/methods/test_groupby_shift_diff.py",
        "tests/groupby/methods/test_is_monotonic.py",
        "tests/groupby/methods/test_nlargest_nsmallest.py",
        "tests/groupby/methods/test_nth.py",
        "tests/groupby/methods/test_quantile.py",
        "tests/groupby/methods/test_rank.py",
        "tests/groupby/methods/test_sample.py",
        "tests/groupby/methods/test_size.py",
        "tests/groupby/methods/test_skew.py",
        "tests/groupby/methods/test_value_counts.py",
        "tests/groupby/test_all_methods.py",
        "tests/groupby/test_api.py",
        "tests/groupby/test_apply_mutate.py",
        "tests/groupby/test_bin_groupby.py",
        "tests/groupby/test_groupby.py",
        "tests/groupby/test_index_as_string.py",
        "tests/groupby/test_libgroupby.py",
        "tests/groupby/test_pipe.py",
        "tests/groupby/test_raises.py",
        "tests/groupby/test_timegrouper.py",
        "tests/groupby/transform/test_transform.py",
    ],
)
CORE_PANEL = (
    "numpy",
    [
        f"_core/tests/test_{name}.py"
        for name in [
            "array_coercion",
            "array_interface",
            "arrayobject",
            "casting_floatingpoint_errors",
            "casting_unittests",
            "conversion_utils",
            "datetime",
            "defchararray",
            "einsum",
            "errstate",
            "function_base",
            "getlimits",
            "half",
            "indexerrors",
            "indexing",
            "item_selection",
            "longdouble",
            "nditer",
            "numerictypes",
            "overrides",
            "records",
            "scalar_ctors",
            "scalarprint",
            "shape_base",
            "stringdtype",
            "strings",
            "ufunc",
            "umath_complex",
            "unicode",
        ]
    ],
)
TIME_PANEL = (
    "pandas",
    [
        "tests/arrays/datetimes/test_constructors.py",
        "tests/arrays/datetimes/test_cumulative.py",
        "tests/arrays/datetimes/test_reductions.py",
        "tests/arrays/period/test_astype.py",
        "tests/arrays/period/test_constructors.py",
        "tests/arrays/period/test_reductions.py",
        "tests/arrays/timedeltas/test_constructors.py",
        "tests/arrays/timedeltas/test_cumulative.py",
        "tests/arrays/timedeltas/test_reductions.py",
        "tests/tseries/frequencies/test_freq_code.py",
        "tests/tseries/frequencies/test_frequencies.py",
        "tests/tseries/frequencies/test_inference.py",
        "tests/tseries/holiday/test_calendar.py",
        "tests/tseries/holiday/test_federal.py",
        "tests/tseries/holiday/test_holiday.py",
        "tests/tseries/holiday/test_observance.py",
        "tests/tseries/offsets/test_business_day.py",
        "tests/tseries/offsets/test_business_hour.py",
        "tests/tseries/offsets/test_business_month.py",
        "tests/tseries/offsets/test_business_quarter.py",
        "tests/tseries/offsets/test_business_year.py",
        "tests/tseries/offsets/test_common.py",
        "tests/tseries/offsets/test_custom_business_hour.py",
        "tests/tseries/offsets/test_custom_business_month.py",
        "tests/tseries/offsets/test_dst.py",
        "tests/tseries/offsets/test_easter.py",
        "tests/tseries/offsets/test_fiscal.py",
        "tests/tseries/offsets/test_index.py",
        "tests/tseries/offsets/test_month.py",
        "tests/tseries/offsets/test_offsets.py",
        "tests/tseries/offsets/test_quarter.py",
        "tests/tseries/offsets/test_week.py",
        "tests/tseries/offsets/test_year.py",
        "tests/tslibs/test_api.py",
        "tests/tslibs/test_array_to_datetime.py",
        "tests/tslibs/test_conversion.py",
        "tests/tslibs/test_fields.py",
        "tests/tslibs/test_libfrequencies.py",
        "tests/tslibs/test_liboffsets.py",
        "tests/tslibs/test_np_datetime.py",
        "tests/tslibs/test_npy_units.py",
        "tests/tslibs/test_parse_iso8601.py",
        "tests/tslibs/test_period.py",
        "tests/tslibs/test_resolution.py",
        "tests/tslibs/test_strptime.py",
        "tests/tslibs/test_timedeltas.py",
        "tests/tslibs/test_timezones.py",
        "tests/tslibs/test_to_offset.py",
        "tests/tslibs/test_tzconversion.py",
    ],
)
ARITHMETIC_PANEL = (
    "pandas",
    [
        f"tests/{folder}/test_{name}.py"
        for folder, names in [
            [
                "arithmetic",
                "array_ops categorical datetime64 interval numeric object period timedelta64",
            ],
            [
                "scalar/interval",
                "arithmetic constructors contains formats interval overlaps",
            ],
            ["scalar/period", "arithmetic asfreq period"],
            ["scalar", "na_scalar nat"],
            ["scalar/timedelta/methods", "as_unit round"],
            ["scalar/timedelta", "arithmetic constructors formats timedelta"],
            [
                "scalar/timestamp/methods",
                "as_unit normalize replace round timestamp_method to_julian_date to_pydatetime tz_convert tz_localize",
            ],
            [
                "scalar/timestamp",
                "arithmetic comparisons constructors formats timestamp timezones",
            ],
        ]
        for name in names.split()
    ],
)
CONVERSION_PANEL = (
    "pandas",
    [
        f"tests/{folder}/test_{name}.py"
        for folder, names in [
            ["dtypes", "common concat dtypes generic inference missing"],
            [
                "dtypes/cast",
                "can_hold_element construct_from_scalar construct_ndarray construct_object_arr dict_compat downcast find_common_type infer_datetimelike infer_dtype maybe_box_native promote",
            ],
            [
                "strings",
                "api case_justify cat extract find_replace get_dummies split_partition string_array strings",
            ],
            ["tools", "to_datetime to_numeric to_time to_timedelta"],
        ]
        for name in names.split()
    ],
)
WINDOW_PANEL = (
    "pandas",
    [
        f"tests/{folder}/test_{name}.py"
        for folder, names in [
            [
                "window",
                "api apply base_indexer cython_aggregations dtypes ewm expanding groupby pairwise rolling rolling_functions rolling_quantile timeseries_window",
            ],
            [
                "resample",
                "base datetime_index period_index resample_api resampler_grouper time_grouper timedelta",
            ],
        ]
        for name in names.split()
    ],
)
RESHAPE_PANEL = (
    "pandas",
    [
        f"tests/{folder}/test_{name}.py"
        for folder, names in (
            (
                "indexing",
                "at categorical chaining_and_caching check_indexer datetime floats iat iloc indexers indexing loc na_indexing partial scalar",
            ),
            (
                "indexing/multiindex",
                "chaining_and_caching datetime getitem iloc loc multiindex partial setitem slice sorted",
            ),
            (
                "reshape",
                "crosstab cut from_dummies get_dummies melt pivot pivot_multilevel qcut union_categoricals util",
            ),
            (
                "reshape/concat",
                "append append_common categorical concat dataframe datetimes empty index invalid series sort",
            ),
            (
                "reshape/merge",
                "join merge merge_asof merge_cross merge_index_as_string merge_ordered multi",
            ),
        )
        for name in names.split()
    ],
)
INDEX_PANEL = (
    "pandas",
    [
        f"tests/indexes/{folder}/test_{name}.py"
        for folder, names in (
            (
                "multi",
                "analytics astype compat constructors conversion copy drop duplicates equivalence formats get_level_values get_set indexing integrity isin join lexsort missing monotonic names partial_indexing reindex reshape setops sorting take",
            ),
            (
                "datetimes",
                "arithmetic constructors date_range datetime formats freq_attr indexing iter join npfuncs ops partial_slicing reindex scalar_compat setops timezones",
            ),
            (
                "period",
                "constructors formats freq_attr indexing join monotonic partial_slicing period period_range resolution scalar_compat searchsorted setops tools",
            ),
            (
                "timedeltas",
                "arithmetic constructors delete formats freq_attr indexing join ops scalar_compat searchsorted setops timedelta timedelta_range",
            ),
        )
        for name in names.split()
    ],
)
FRAME_PANEL = (
    "pandas",
    [
        f"tests/frame/methods/test_{name}.py"
        for name in [
            "align",
            "assign",
            "astype",
            "clip",
            "compare",
            "convert_dtypes",
            "count",
            "cov_corr",
            "describe",
            "diff",
            "drop",
            "drop_duplicates",
            "dropna",
            "duplicated",
            "fillna",
            "interpolate",
            "isin",
            "join",
            "map",
            "nlargest",
            "quantile",
            "rank",
            "reindex",
            "rename",
            "replace",
            "reset_index",
            "set_index",
            "shift",
            "sort_index",
            "sort_values",
            "transpose",
            "value_counts",
        ]
    ],
)
SIGNAL_PANEL = (
    "scipy",
    [
        "signal/tests/test_array_tools.py",
        "signal/tests/test_cont2discrete.py",
        "signal/tests/test_dltisys.py",
        "signal/tests/test_fir_filter_design.py",
        "signal/tests/test_ltisys.py",
        "signal/tests/test_max_len_seq.py",
        "signal/tests/test_peak_finding.py",
        "signal/tests/test_result_type.py",
        "signal/tests/test_savitzky_golay.py",
        "signal/tests/test_short_time_fft.py",
        "signal/tests/test_spectral.py",
        "signal/tests/test_splines.py",
        "signal/tests/test_upfirdn.py",
        "signal/tests/test_waveforms.py",
        "signal/tests/test_wavelets.py",
        "signal/tests/test_windows.py",
    ],
)
MATRICES_PANEL = (
    "scipy",
    [
        "sparse/tests/test_arithmetic1d.py",
        "sparse/tests/test_array_api.py",
        "sparse/tests/test_common1d.py",
        "sparse/tests/test_coo.py",
        "sparse/tests/test_csc.py",
        "sparse/tests/test_csr.py",
        "sparse/tests/test_dok.py",
        "sparse/tests/test_extract.py",
        "sparse/tests/test_indexing1d.py",
        "sparse/tests/test_matrix_io.py",
        "sparse/tests/test_minmax1d.py",
        "sparse/tests/test_spfuncs.py",
        "sparse/tests/test_sputils.py",
        "linalg/tests/test_batch.py",
        "linalg/tests/test_blas.py",
        "linalg/tests/test_decomp_cholesky.py",
        "linalg/tests/test_decomp_cossin.py",
        "linalg/tests/test_decomp_ldl.py",
        "linalg/tests/test_decomp_lu.py",
        "linalg/tests/test_decomp_polar.py",
        "linalg/tests/test_fblas.py",
        "linalg/tests/test_matmul_toeplitz.py",
        "linalg/tests/test_procrustes.py",
        "linalg/tests/test_sketches.py",
        "linalg/tests/test_solve_toeplitz.py",
        "linalg/tests/test_solvers.py",
        "linalg/tests/test_special_matrices.py",
    ],
)
GRAPH_PANEL = (
    "networkx",
    [
        f"{d}/tests/test_{name}.py"
        for d, names in [
            (
                "algorithms/assortativity",
                "connectivity correlation mixing neighbor_degree pairs",
            ),
            (
                "algorithms/centrality",
                "betweenness_centrality betweenness_centrality_subset closeness_centrality current_flow_betweenness_centrality current_flow_betweenness_centrality_subset current_flow_closeness degree_centrality dispersion eigenvector_centrality group harmonic_centrality katz_centrality laplacian_centrality load_centrality percolation_centrality reaching second_order_centrality subgraph trophic voterank",
            ),
            (
                "algorithms/components",
                "attracting biconnected connected semiconnected strongly_connected weakly_connected",
            ),
            ("algorithms/operators", "all binary product unary"),
            (
                "algorithms/shortest_paths",
                "astar dense dense_numpy generic unweighted weighted",
            ),
            ("algorithms/traversal", "beamsearch bfs dfs edgebfs edgedfs"),
            (
                "algorithms/tree",
                "branchings coding decomposition mst operations recognition",
            ),
            (
                "classes",
                "coreviews digraph digraph_historical filters function graph graph_historical graphviews multidigraph multigraph reportviews special subgraphviews",
            ),
        ]
        for name in names.split()
    ],
)
OPTIMIZE_PANEL = (
    "scipy",
    [
        f"optimize/tests/test_{name}.py"
        for name in [
            "bracket",
            "chandrupatla",
            "zeros",
            "_root",
            "minpack",
            "_numdiff",
            "lsq_linear",
            "least_squares",
            "nonlin",
            "tnc",
            "isotonic_regression",
            "linear_assignment",
            "slsqp",
            "constraints",
            "linesearch",
            "nnls",
            "hessian_update_strategy",
            "_spectral",
            "trustregion_exact",
        ]
    ],
)
NUMERICAL_PANEL = (
    "scipy",
    [
        "integrate/tests/test_banded_ode_solvers.py",
        "integrate/tests/test_bvp.py",
        "integrate/tests/test_integrate.py",
        "integrate/tests/test_tanhsinh.py",
        "interpolate/tests/test_bary_rational.py",
        "interpolate/tests/test_bsplines.py",
        "interpolate/tests/test_interpolate.py",
        "interpolate/tests/test_ndgriddata.py",
        "interpolate/tests/test_pade.py",
        "interpolate/tests/test_polyint.py",
        "interpolate/tests/test_rbf.py",
        "interpolate/tests/test_rgi.py",
    ],
)
WIDTH_PANEL = (
    "scipy",
    [f for f in NUMERICAL_PANEL[1] if f != "integrate/tests/test_tanhsinh.py"],
)
FRESH_PANEL = (
    "pandas",
    [
        "tests/indexes/base_class/test_constructors.py",
        "tests/indexes/base_class/test_formats.py",
        "tests/indexes/base_class/test_indexing.py",
        "tests/indexes/base_class/test_pickle.py",
        "tests/indexes/base_class/test_reshape.py",
        "tests/indexes/base_class/test_setops.py",
        "tests/indexes/base_class/test_where.py",
        "tests/indexes/categorical/test_append.py",
        "tests/indexes/categorical/test_astype.py",
        "tests/indexes/categorical/test_category.py",
        "tests/indexes/categorical/test_constructors.py",
        "tests/indexes/categorical/test_equals.py",
        "tests/indexes/categorical/test_fillna.py",
        "tests/indexes/categorical/test_formats.py",
        "tests/indexes/categorical/test_indexing.py",
        "tests/indexes/categorical/test_map.py",
        "tests/indexes/categorical/test_reindex.py",
        "tests/indexes/categorical/test_setops.py",
        "tests/indexes/datetimelike_/test_drop_duplicates.py",
        "tests/indexes/datetimelike_/test_equals.py",
        "tests/indexes/datetimelike_/test_indexing.py",
        "tests/indexes/datetimelike_/test_is_monotonic.py",
        "tests/indexes/datetimelike_/test_nat.py",
        "tests/indexes/datetimelike_/test_sort_values.py",
        "tests/indexes/datetimelike_/test_value_counts.py",
        "tests/indexes/interval/test_astype.py",
        "tests/indexes/interval/test_constructors.py",
        "tests/indexes/interval/test_equals.py",
        "tests/indexes/interval/test_formats.py",
        "tests/indexes/interval/test_indexing.py",
        "tests/indexes/interval/test_interval.py",
        "tests/indexes/interval/test_interval_range.py",
        "tests/indexes/interval/test_interval_tree.py",
        "tests/indexes/interval/test_join.py",
        "tests/indexes/interval/test_pickle.py",
        "tests/indexes/interval/test_setops.py",
        "tests/indexes/numeric/test_astype.py",
        "tests/indexes/numeric/test_indexing.py",
        "tests/indexes/numeric/test_join.py",
        "tests/indexes/numeric/test_numeric.py",
        "tests/indexes/numeric/test_setops.py",
        "tests/indexes/object/test_astype.py",
        "tests/indexes/object/test_indexing.py",
        "tests/indexes/ranges/test_constructors.py",
        "tests/indexes/ranges/test_indexing.py",
        "tests/indexes/ranges/test_join.py",
        "tests/indexes/ranges/test_range.py",
        "tests/indexes/string/test_astype.py",
        "tests/indexes/string/test_indexing.py",
        "tests/indexes/test_any_index.py",
        "tests/indexes/test_base.py",
        "tests/indexes/test_common.py",
        "tests/indexes/test_datetimelike.py",
        "tests/indexes/test_engines.py",
        "tests/indexes/test_frozen.py",
        "tests/indexes/test_index_new.py",
        "tests/indexes/test_indexing.py",
        "tests/indexes/test_numpy_compat.py",
        "tests/indexes/test_old_base.py",
        "tests/indexes/test_setops.py",
        "tests/indexes/test_subclass.py",
    ],
)
SCOUT_PANEL = ("pandas", ARRAY_PANEL[1] + ARITHMETIC_PANEL[1])
STRESS_PANEL = ("pandas", ARITHMETIC_PANEL[1] + CONVERSION_PANEL[1])
MIXED_PANEL = (
    "pandas",
    STRESS_PANEL[1]
    + FRESH_PANEL[1]
    + [
        "tests/apply/test_frame_apply.py",
        "tests/apply/test_frame_apply_relabeling.py",
        "tests/apply/test_frame_transform.py",
        "tests/apply/test_invalid_arg.py",
        "tests/apply/test_series_apply.py",
        "tests/apply/test_series_apply_relabeling.py",
        "tests/apply/test_series_transform.py",
        "tests/apply/test_str.py",
        "tests/base/test_constructors.py",
        "tests/base/test_conversion.py",
        "tests/base/test_fillna.py",
        "tests/base/test_misc.py",
        "tests/base/test_transpose.py",
        "tests/base/test_unique.py",
        "tests/base/test_value_counts.py",
        "tests/construction/test_extract_array.py",
        "tests/generic/test_duplicate_labels.py",
        "tests/generic/test_finalize.py",
        "tests/generic/test_frame.py",
        "tests/generic/test_generic.py",
        "tests/generic/test_label_or_level_utils.py",
        "tests/generic/test_series.py",
        "tests/reductions/test_reductions.py",
        "tests/reductions/test_stat_reductions.py",
    ],
)
PILOT_PANEL = ("pandas", ARRAY_PANEL[1] + CONVERSION_PANEL[1])
TRANSFER_PANEL = ("pandas", CONVERSION_PANEL[1] + WINDOW_PANEL[1])
STRIPE_PANEL = ("pandas", ARITHMETIC_PANEL[1] + TIME_PANEL[1])
LARGE_PANEL = ("pandas", EXTENSION_PANEL[1] + CONTAINER_PANEL[1])
PANDAS_COMBINED_PANEL = ("pandas", ARRAY_PANEL[1] + WINDOW_PANEL[1])
COMBINED_PANEL = ("scipy", SIGNAL_PANEL[1] + MATRICES_PANEL[1])
GEOMETRY_PANEL = (
    "scipy",
    [
        f"{folder}/tests/test_{name}.py"
        for folder, names in (
            ("cluster", "disjoint_set hierarchy vq"),
            (
                "spatial",
                "_procrustes distance hausdorff kdtree slerp spherical_voronoi",
            ),
            (
                "interpolate",
                "bary_rational bsplines fitpack fitpack2 interpnd interpolate ndgriddata pade polyint rbf",
            ),
        )
        for name in names.split()
    ],
)
COLD_NUMPY_PANEL = (
    "numpy",
    [
        f"{folder}/tests/test_{name}.py"
        for folder, names in (
            (
                "ma",
                "arrayobject core deprecations extras mrecords old_ma regression subclassing",
            ),
            (
                "polynomial",
                "chebyshev classes hermite hermite_e laguerre legendre polynomial polyutils printing symbol",
            ),
            ("fft", "helper pocketfft"),
            ("linalg", "deprecations linalg regression"),
        )
        for name in names.split()
    ],
)
LIB_PANEL = (
    "numpy",
    [
        f"lib/tests/test_{name}.py"
        for name in [
            "array_utils",
            "arraypad",
            "arraysetops",
            "arrayterator",
            "function_base",
            "histograms",
            "index_tricks",
            "mixins",
            "nanfunctions",
            "packbits",
            "polynomial",
            "recfunctions",
            "shape_base",
            "stride_tricks",
            "twodim_base",
            "type_check",
            "ufunclike",
        ]
    ],
)
SKLEARN_PANEL = (
    "sklearn",
    [
        f"{folder}/tests/test_{name}.py"
        for folder, names in (
            (
                "preprocessing",
                "common data discretization encoders function_transformer label polynomial target_encoder",
            ),
            ("metrics", "classification ranking regression"),
        )
        for name in names.split()
    ],
)
SHOCK_PANEL = (
    "sklearn",
    [
        f"{folder}/tests/test_{name}.py"
        for folder, names in (
            (
                "feature_selection",
                "base chi2 feature_select from_model mutual_info rfe sequential variance_threshold",
            ),
            ("impute", "base common impute knn"),
            ("compose", "column_transformer target"),
        )
        for name in names.split()
    ],
)
POOL_PANEL = ("sklearn", SHOCK_PANEL[1] + SKLEARN_PANEL[1])
FANOUT_PANEL = (
    "sklearn",
    [
        "neighbors/tests/test_kd_tree.py",
        "manifold/tests/test_mds.py",
        "cluster/tests/test_mean_shift.py",
        "covariance/tests/test_graphical_lasso.py",
        "neighbors/tests/test_ball_tree.py",
        "cluster/tests/test_affinity_propagation.py",
        "cluster/tests/test_dbscan.py",
        "covariance/tests/test_covariance.py",
    ],
)
UNION_PANEL = ("sklearn", POOL_PANEL[1] + FANOUT_PANEL[1])
SKLEARN_PANELS = (SKLEARN_PANEL, SHOCK_PANEL, POOL_PANEL, FANOUT_PANEL, UNION_PANEL)
ROOT = Path(__file__).resolve().parents[3]


def scenario(profiles, workers):
    if not profiles or len({len(p) for p in profiles}) != 1 or workers < 1:
        raise ValueError("Expected aligned observations and positive worker count")
    vectors = list(zip(*profiles))
    loads = [[0] * len(profiles) for _ in range(workers)]
    shards = [[] for _ in loads]
    for i in sorted(range(len(vectors)), key=lambda j: -max(vectors[j])):
        x = vectors[i]
        w = min(
            range(workers), key=lambda j, x=x: sum(a * b for a, b in zip(loads[j], x))
        )
        shards[w].append(i)
        loads[w] = [a + b for a, b in zip(loads[w], x)]
    return [sorted(s) for s in shards]


def plan(samples, method):
    profiles = [s["us"] for s in samples]
    if method == "scenario":
        return scenario(profiles, 3)
    setup = median(round(s["process_ns"] / 1000) - sum(s["us"]) for s in samples)
    tasks = [("suite", median(v)) for v in zip(*profiles)]
    return schedule(tasks, {"suite": setup}, 3, "hybrid")["shards"]


def execute(
    base,
    project,
    order=None,
    reference=None,
    *,
    protocol=False,
    collect=False,
    inline=None,
    files_subset=None,
    notify=False,
    feedback_start=None,
    bytecode=None,
    stable_examples=False,
):
    key = f"inline-{inline['worker']}" if inline else order[0] if order else "all"
    if project in (
        SERIES_PANEL,
        DATETIME_PANEL,
        FRAME_PANEL,
        INDEX_PANEL,
        RESHAPE_PANEL,
        ARRAY_PANEL,
        WINDOW_PANEL,
        CONVERSION_PANEL,
        ARITHMETIC_PANEL,
        TIME_PANEL,
        AGGREGATE_PANEL,
        CORE_PANEL,
        CONTAINER_PANEL,
        EXTENSION_PANEL,
        LIB_PANEL,
        COLD_NUMPY_PANEL,
        GEOMETRY_PANEL,
        SIGNAL_PANEL,
        MATRICES_PANEL,
        COMBINED_PANEL,
        PANDAS_COMBINED_PANEL,
        LARGE_PANEL,
        STRIPE_PANEL,
        TRANSFER_PANEL,
        PILOT_PANEL,
        STRESS_PANEL,
        SCOUT_PANEL,
        FRESH_PANEL,
        NUMERICAL_PANEL,
        OPTIMIZE_PANEL,
        WIDTH_PANEL,
        GRAPH_PANEL,
        MIXED_PANEL,
        *SKLEARN_PANELS,
    ):
        base = base / str(key)
        base.mkdir(exist_ok=True)
    report = base / f"report-{key}.json"
    report.write_text(json.dumps(inline if inline else order))
    env = dict(
        os.environ,
        PYTHONPATH=str(ROOT),
        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONHASHSEED="0",
        PYTEST_ADDOPTS="",
        D22_REPORT=str(report),
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        VECLIB_MAXIMUM_THREADS="1",
    )
    capture_mode = xml_mode = None
    if bytecode is not None:
        if len(bytecode) == 3:
            mode, prefix, capture_mode = bytecode
            if capture_mode in ("xmlstock", "xmlfused"):
                xml_mode = capture_mode[3:]
                capture_mode = None
                env["D153_XML"] = xml_mode
            elif mode != "switch" or capture_mode not in ("stock", "guard"):
                raise ValueError("Invalid capture mode")
            else:
                env["D148_CAPTURE"] = capture_mode
        else:
            mode, prefix = bytecode
        if (
            mode not in ("off", "one", "all", "switch", "observe")
            or not prefix.is_absolute()
            or not prefix.is_dir()
        ):
            raise ValueError("Invalid bytecode configuration")
        writer = mode in ("all", "observe") or (
            mode in ("one", "switch") and inline["worker"] == 0
        )
        env["PYTHONPYCACHEPREFIX"] = str(prefix)
        if writer:
            del env["PYTHONDONTWRITEBYTECODE"]
    package, files = (
        project if isinstance(project, tuple) else (project, FILES[project])
    )
    if project in SKLEARN_PANELS:
        env["SKLEARN_TESTS_GLOBAL_RANDOM_SEED"] = "42"
    if files_subset is not None:
        files = files_subset
    pkg = Path(sysconfig.get_path("platlib")) / package
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "--tb=short",
        "--disable-warnings",
        "-p",
        "no:cacheprovider",
        "-p",
        "research.shards.large.plugin",
        "--rootdir",
        pkg,
        *[pkg / f for f in files],
    ]
    if project in (
        FFT_PANEL,
        NDIMAGE_PANEL,
        GROUPBY_PANEL,
        SERIES_PANEL,
        DATETIME_PANEL,
        FRAME_PANEL,
        INDEX_PANEL,
        RESHAPE_PANEL,
        ARRAY_PANEL,
        WINDOW_PANEL,
        CONVERSION_PANEL,
        ARITHMETIC_PANEL,
        TIME_PANEL,
        AGGREGATE_PANEL,
        CORE_PANEL,
        CONTAINER_PANEL,
        EXTENSION_PANEL,
        LIB_PANEL,
        COLD_NUMPY_PANEL,
        GEOMETRY_PANEL,
        SIGNAL_PANEL,
        MATRICES_PANEL,
        COMBINED_PANEL,
        PANDAS_COMBINED_PANEL,
        LARGE_PANEL,
        STRIPE_PANEL,
        TRANSFER_PANEL,
        PILOT_PANEL,
        STRESS_PANEL,
        SCOUT_PANEL,
        FRESH_PANEL,
        NUMERICAL_PANEL,
        OPTIMIZE_PANEL,
        WIDTH_PANEL,
        GRAPH_PANEL,
        MIXED_PANEL,
        *SKLEARN_PANELS,
    ):
        cmd.extend(["-p", "research.shards.large.fft_seed"])
    if inline and inline.get("filter_cache"):
        cmd.extend(["-p", "research.shards.large.filter_cache"])
    if inline and "stream" in inline:
        cmd.extend(["-p", "research.shards.large.stream_runner"])
    if project == LARGE_PANEL and inline and not inline.get("natural_registration"):
        cmd.extend(["-p", "research.shards.large.decimal_setup"])
    if project == COLD_NUMPY_PANEL and inline:
        cmd.extend(["-p", "research.shards.large.ma_setup"])
    if protocol:
        cmd.extend(["-p", "research.shards.large.protocol"])
    if bytecode is not None and mode == "observe":
        cmd.extend(["-p", "research.shards.large.import_observer"])
    if bytecode is not None and mode == "switch":
        cmd.extend(["-p", "research.shards.large.handoff"])
    if xml_mode:
        cmd.extend(["-p", "research.shards.large.junit_fuse"])
    if capture_mode:
        cmd.extend(["-p", "research.shards.large.capture_guard"])
    if stable_examples:
        cmd.extend(["-p", "research.shards.large.stable_examples"])
    if collect:
        cmd.append("--collect-only")
    if notify:
        from . import notice

        cmd.extend(["-p", "research.shards.large.notice_worker"])
    start = clock()
    if notify:
        proc, notices = notice.launch(cmd, base, env, feedback_start)
    else:
        proc = subprocess.run(
            cmd, cwd=base, env=env, capture_output=True, timeout=180, check=False
        )
    elapsed = clock() - start
    if proc.returncode and not (
        feedback_start is not None and proc.returncode == 1 and reference is not None
    ):
        if stable_examples:
            diagnostics = json.loads(report.read_bytes())
            if isinstance(diagnostics, dict) and diagnostics.get("diagnostics"):
                raise RuntimeError(diagnostics["diagnostics"])
        raise RuntimeError(proc.stdout[-1400:], proc.stderr[-500:])
    raw = json.loads(report.read_text())
    ids = raw["ids"]
    # Dynamic files are known only after claiming. Project the reference
    # by ID here, then verify the exact collected order against the log
    # and the full reference in stream.replay.
    stream_feedback = inline and "stream" in inline and feedback_start is not None
    if stream_feedback:
        by_id = dict(zip(reference["ids"], reference["outcomes"]))
        reference = {"ids": ids, "outcomes": [by_id[n] for n in ids]}
    if not ids or len(set(ids)) != len(ids) or (reference and ids != reference["ids"]):
        raise ValueError("Collection drift")
    if collect:
        if raw["reports"]:
            raise ValueError("Execution during collection")
        return ids
    if inline:
        order = raw["shards"][inline["worker"]]
    selected = list(range(len(ids))) if order is None else order
    if inline and inline.get("priority"):
        selected = sorted(selected, key=lambda i: inline["priority"] not in ids[i])
    phases = {}
    times = {}
    for n, p, outcome, xfail, us in raw["reports"]:
        phases.setdefault(n, []).append([p, outcome, xfail])
        times[n] = times.get(n, 0) + us
    if list(phases) != [ids[i] for i in selected]:
        raise ValueError("Order drift")
    outcomes = list(phases.values())
    if reference and outcomes != [reference["outcomes"][i] for i in selected]:
        i, actual = next(
            (i, phases)
            for i, phases in zip(selected, outcomes)
            if phases != reference["outcomes"][i]
        )
        raise ValueError(
            f"Verdict drift for {ids[i]}: expected {reference['outcomes'][i]}, got {actual}"
        )
    result = {"process_ns": elapsed, "us": list(times.values())}
    if bytecode is not None:
        if mode == "switch":
            if raw.get("startup_writer") is not writer:
                raise ValueError("Initial writer drift")
            result["startup_writer"] = writer
            writer = True
        if raw["bytecode"] != [str(prefix), writer]:
            raise ValueError("Bytecode flags drift")
        result["writer"] = writer
        if mode == "observe":
            result.update(at_start=raw["at_start"], at_finish=raw["at_finish"])
    if xml_mode:
        from .junit_check import check as check_xml

        result["junit"] = check_xml(base / "test-data.xml", phases, times, raw["junit"])
    if capture_mode:
        result["capture_guard"] = raw["capture_guard"]
    if stable_examples:
        result["properties"] = raw["properties"]
    if "filter_counts" in raw:
        result["filter_counts"] = raw["filter_counts"]
    if feedback_start is not None:
        failed = [
            ids[i]
            for i in selected
            if ["call", "failed", False] in reference["outcomes"][i]
        ]
        stamps = raw.get("failures", [])
        setup = [
            ids[i]
            for i in selected
            if ["setup", "failed", False] in reference["outcomes"][i]
        ]
        errors = raw.get("setup_failures", [])
        if [n for n, _ in errors] != setup:
            raise ValueError("Unexpected setup reports")
        if errors:
            result["setup_ns"] = [[n, t - feedback_start] for n, t in errors]
        if (
            proc.returncode != int(bool(failed or setup))
            or [n for n, _ in stamps] != failed
        ):
            raise ValueError("Unexpected failure reports")
        result["reports_ns"] = [[n, t - feedback_start] for n, t in stamps]
        result["execution"] = [ids[i] for i in selected]
        if notify:
            result["notices"] = notices
            notice.audit(result, clock() - feedback_start)
    if inline:
        result.update(shards=raw["shards"], plan_ns=raw["plan_ns"])
        if inline.get("scout"):
            result.update({k: raw[k] for k in ("transition", "counts", "wait_ns")})
        if inline.get("pilot"):
            result.update(pilot_count=raw["pilot_count"], wait_ns=raw["wait_ns"])
        if "stream" in inline:
            result.update(claims=raw["claims"], collect_ns=raw["collect_ns"])
        if "queue" in inline:
            result.update({k: raw[k] for k in ("batches", "claims", "dispatch_ns")})
    if protocol:
        if [n for n, _ in raw["protocol"]] != [ids[i] for i in selected]:
            raise ValueError("Protocol order drift")
        result["protocol_us"] = [v for _, v in raw["protocol"]]
    if reference is None or stream_feedback:
        result.update(ids=ids, outcomes=outcomes)
    return result


def measure(base, project, rng):
    start = clock()
    first = execute(base, project)
    ref = {"ids": first.pop("ids"), "outcomes": first.pop("outcomes")}
    samples = [
        first,
        execute(base, project, reference=ref),
        execute(base, project, reference=ref),
    ]
    calibration = clock() - start
    print(project, len(ref["ids"]), calibration / 1e9, flush=True)
    rows = []
    for block in range(7):
        methods = ["hybrid", "scenario"]
        rng.shuffle(methods)
        row = {}
        for m in methods:
            start = clock()
            shards = plan(samples, m)
            planned = clock()
            if sorted(i for s in shards for i in s) != list(range(len(ref["ids"]))):
                raise ValueError("Missing items")
            with ThreadPoolExecutor(max_workers=3) as pool:
                runs = list(pool.map(lambda s: execute(base, project, s, ref), shards))
            row[m] = {
                "shards": shards,
                "plan_ns": planned - start,
                "wall_ns": clock() - start,
                "runs": runs,
            }
        rows.append(row)
        print(project, block, flush=True)
    return {**ref, "samples": samples, "calibration_ns": calibration, "rows": rows}


if __name__ == "__main__":
    rng = Random(2047)
    data = {
        "python": platform.python_version(),
        "machine": platform.machine(),
        "system": platform.system(),
        "packages": {p: version(p) for p in FILES},
        "projects": {},
    }
    with TemporaryDirectory(dir=ROOT / "build") as tmp:
        for project in FILES:
            data["projects"][project] = measure(Path(tmp), project, rng)
    with Path(sys.argv[1]).open("x") as out:
        json.dump(data, out, separators=(",", ":"))
        out.write("\n")
