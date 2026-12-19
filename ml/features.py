import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

KMEANS_COLS = [
    "Age",
    "TotalWorkingYears",
    "YearsAtCompany",
    "YearsInCurrentRole",
    "NumCompaniesWorked",
    "YearsSinceLastPromotion",
]

PCA_COLS = [
    "Age",
    "TotalWorkingYears",
    "YearsAtCompany",
    "YearsInCurrentRole",
    "YearsSinceLastPromotion",
    "YearsWithCurrManager",
]


class HRFeatureEngineer(BaseEstimator, TransformerMixin):
    """Leak-free sklearn transformer for IBM HR engineered features.

    Fits K-Means career personas, hierarchical JobRole groups (using training
    target y in log-space), and optional PCA components strictly inside fit().
    """

    def __init__(
        self,
        add_ratios: bool = True,
        add_kmeans: bool = True,
        add_rolegroup: bool = True,
        use_pca: bool = False,
        n_kmeans: int = 4,
        n_rolegroups: int = 3,
        pca_components: int = 4,
        linkage_method: str = "average",
        random_state: int = 42,
    ):
        self.add_ratios = add_ratios
        self.add_kmeans = add_kmeans
        self.add_rolegroup = add_rolegroup
        self.use_pca = use_pca
        self.n_kmeans = n_kmeans
        self.n_rolegroups = n_rolegroups
        self.pca_components = pca_components
        self.linkage_method = linkage_method
        self.random_state = random_state

    def fit(self, X: pd.DataFrame, y=None):
        X_df = X.copy()

        if self.add_kmeans:
            self.km_scaler_ = StandardScaler()
            X_km_scaled = self.km_scaler_.fit_transform(X_df[KMEANS_COLS])
            self.kmeans_ = KMeans(
                n_clusters=self.n_kmeans,
                init="k-means++",
                n_init=20,
                random_state=self.random_state,
            )
            labels = self.kmeans_.fit_predict(X_km_scaled)
            # Order cluster IDs deterministically by mean TotalWorkingYears
            order = (
                pd.DataFrame({"c": labels, "exp": X_df["TotalWorkingYears"].values})
                .groupby("c")["exp"]
                .mean()
                .sort_values()
                .index.tolist()
            )
            default_names = [
                "Early_Career",
                "Mid_Career_Tenured",
                "Experienced_Lateral",
                "Veteran_Leader",
            ]
            self.persona_map_ = {}
            for rank, raw_id in enumerate(order):
                name = (
                    default_names[rank]
                    if self.n_kmeans == 4 and rank < len(default_names)
                    else f"Persona_{rank}"
                )
                self.persona_map_[raw_id] = name

        if self.add_rolegroup:
            if y is None:
                raise ValueError("HRFeatureEngineer requires y (log-income) when add_rolegroup=True.")
            y_arr = np.asarray(y, dtype=float)
            agg_df = pd.DataFrame(
                {
                    "JobRole": X_df["JobRole"].values,
                    "log_income": y_arr,
                    "TotalWorkingYears": X_df["TotalWorkingYears"].values,
                }
            )
            agg_spec = {
                "median_log_income": ("log_income", "median"),
                "mean_TotalWorkingYears": ("TotalWorkingYears", "mean"),
            }
            if "JobLevel" in X_df.columns:
                agg_df["JobLevel"] = X_df["JobLevel"].values
                agg_spec["mean_JobLevel"] = ("JobLevel", "mean")

            role_stats = agg_df.groupby("JobRole").agg(**agg_spec)
            role_scaled = StandardScaler().fit_transform(role_stats)
            Z = linkage(role_scaled, method=self.linkage_method, metric="euclidean")
            raw_groups = fcluster(Z, t=self.n_rolegroups, criterion="maxclust")
            role_stats["raw_group"] = raw_groups

            # Order role groups deterministically from lowest to highest median log income
            group_order = (
                role_stats.groupby("raw_group")["median_log_income"]
                .mean()
                .sort_values()
                .index.tolist()
            )
            group_names = (
                ["Entry_Operational", "Mid_Specialist", "Senior_Leadership"]
                if self.n_rolegroups == 3
                else [f"RoleGroup_{i}" for i in range(self.n_rolegroups)]
            )
            group_id_to_name = {gid: group_names[idx] for idx, gid in enumerate(group_order)}
            self.role_group_map_ = {
                role: group_id_to_name[int(grp)]
                for role, grp in zip(role_stats.index, raw_groups)
            }

        if self.use_pca:
            self.pca_scaler_ = StandardScaler()
            X_pca_scaled = self.pca_scaler_.fit_transform(X_df[PCA_COLS])
            self.pca_ = PCA(n_components=self.pca_components, random_state=self.random_state)
            self.pca_.fit(X_pca_scaled)

        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        X_out = X.copy()

        if self.add_ratios:
            X_out["YearsPerCompany"] = X_out["TotalWorkingYears"] / (
                X_out["NumCompaniesWorked"] + 1.0
            )
            X_out["TenureRatio"] = X_out["YearsAtCompany"] / (
                X_out["TotalWorkingYears"] + 1.0
            )
            X_out["PromotionGap"] = X_out["YearsSinceLastPromotion"] / (
                X_out["YearsAtCompany"] + 1.0
            )

        if self.add_kmeans:
            km_labels = self.kmeans_.predict(self.km_scaler_.transform(X_out[KMEANS_COLS]))
            X_out["CareerPersona"] = [self.persona_map_[int(lbl)] for lbl in km_labels]

        if self.add_rolegroup:
            X_out["RoleGroup"] = (
                X_out["JobRole"].map(self.role_group_map_).fillna("Mid_Specialist")
            )

        if self.use_pca:
            pcs = self.pca_.transform(self.pca_scaler_.transform(X_out[PCA_COLS]))
            X_out = X_out.drop(columns=PCA_COLS)
            for i in range(pcs.shape[1]):
                X_out[f"Exp_PC{i + 1}"] = pcs[:, i]

        return X_out
