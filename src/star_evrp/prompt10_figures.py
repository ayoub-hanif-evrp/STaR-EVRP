
"""Publication-sized supplementary figures rendered from verified aggregate tables."""

from datetime import datetime, timezone

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from star_evrp.phase6_archive import write_json
from star_evrp.phase4_results import file_sha
from star_evrp.prompt10_runner import BASELINES, MIN, MODES, NPP, PROD, PROD_NPP


NAVY, TEAL, AMBER, SLATE, BLUE = "#1E293B", "#0D9488", "#B45309", "#64748B", "#2563EB"
PALETTE = {"CON":SLATE,"MWR":BLUE,"QBR":AMBER,MIN:NAVY,PROD:TEAL,NPP:SLATE,PROD_NPP:AMBER}
MARKERS = {"CON":"x","MWR":"s","QBR":"^",MIN:"o",PROD:"D",NPP:"s",PROD_NPP:"^"}


def frame(ylabel, xlabel, title, subtitle, *, height=90):
    fig, ax=plt.subplots(figsize=(178/25.4,height/25.4))
    fig.subplots_adjust(left=.12,right=.967,bottom=.225,top=.765)
    ax.set(xlabel=xlabel,ylabel=ylabel)
    ax.grid(axis="y",color="#E2E8F0",lw=.65)
    fig.text(.12,.94,title,size=11,weight="bold",va="top")
    fig.text(.12,.855,subtitle,size=8,va="top",color=NAVY)
    return fig,ax


def methods_plot(rows, methods, xlabel, ylabel, title, note, categories, *, field, value):
    fig,ax=frame(ylabel,xlabel,title,note)
    positions=[k for k,_ in categories] if field=="target" else list(range(len(categories)))
    for method in methods:
        cell={r[field]:r for r in rows if r["method"]==method}
        ax.plot(positions,[cell[k][value] for k,_ in categories],
                ls="-" if method in MODES else (0,(4,2)),marker=MARKERS[method],ms=8.8 if method==MIN else 4.8,
                color=PALETTE[method],mfc="white" if method==MIN else PALETTE[method],label=method)
    ax.set_xticks(positions,[label for _,label in categories])
    margin=.10*(positions[-1]-positions[0])
    ax.set_xlim(positions[0]-margin,positions[-1]+margin)
    fig.legend(*ax.get_legend_handles_labels(),loc="lower center",bbox_to_anchor=(.52,.025),ncol=len(methods),
               frameon=False,handlelength=1.65,columnspacing=1.25,fontsize=7.7)
    return fig


def budget_tradeoff(rows):
    fig,ax=frame("Mean reliability (%)","Mean incremental search draws (thousands)",
                 "Reliability and consumed simulation work",
                 "Holdout · 2,321 exposed routes · paired marks nearly coincide",height=95)
    symbols={"c24":"s","c64":"o","s8192":"^","c64_seed2":"D"}
    offsets={"c24":(6,9),"c64":(-8,11),"s8192":(6,9)}
    captions={"c24":"24 candidate cap","c64":"64 candidate cap · both seeds","s8192":"8,192 draw cap"}
    for row in rows:
        m,p=row["method"],row["profile"]
        x,y=row["mean_search_draws"]/1000,row["mean_R_pct"]
        ax.plot(x,y,color=PALETTE[m],marker=symbols[p],mfc="none" if m==MIN else PALETTE[m],
                ms=9 if m==MIN else 4.1,ls="",zorder=4 if p=="c64_seed2" else 3)
        # Method and profile remain identifiable in grayscale by fill and glyph.
        if m==MIN and p in captions:
            dx,dy=offsets[p]
            ax.annotate(captions[p],(x,y),xytext=(dx,dy),textcoords="offset points",fontsize=7.2,
                        ha="right" if dx<0 else "left")
    ax.margins(x=.20,y=.29)
    for m in MODES:
        ax.plot([],[],color=PALETTE[m],marker="o",mfc="white" if m==MIN else PALETTE[m],ls="",label=m)
    fig.legend(*ax.get_legend_handles_labels(),loc="lower center",bbox_to_anchor=(.53,.018),frameon=False,ncol=2)
    return fig


def paired_forest(rows):
    fig,ax=frame("","Paired reliability difference (percentage points)","Product minus minimum screening",
                 "Exploratory paired effects · 95% family-stratified parent intervals",height=94)
    fig.subplots_adjust(left=.31,bottom=.195)
    labels={"e1dev: PROD - MIN":"Development · target 0.95",
            "e2 0.9: PROD - MIN":"Holdout · target 0.90","e1: PROD - MIN":"Holdout · target 0.95",
            "e2 0.99: PROD - MIN":"Holdout · target 0.99"}
    lookup={r["comparison"]:r for r in rows if r["metric"]=="reliability_pp"}
    plotted=[(label,lookup[k]) for k,label in labels.items() if k in lookup]
    ax.axvline(0,ls=(0,(3,2)),color=SLATE,lw=.8)
    for j,(label,r) in enumerate(plotted):
        y=len(plotted)-1-j
        ax.plot([r["lo95"],r["hi95"]],[y,y],color=TEAL if "Holdout" in label else SLATE,lw=1.4)
        ax.plot(r["mean"],y,marker="D" if "Holdout" in label else "s",color=TEAL if "Holdout" in label else SLATE,ms=4.8)
    ax.set_yticks(range(len(plotted)),[x[0] for x in reversed(plotted)])
    ax.set_ylim(-.55,len(plotted)-.45)
    ax.margins(x=.22)
    return fig


def timing_plot(rows):
    fig,ax=frame("Median search wall time (ms)","Mean incremental search draws (thousands)",
                 "Serial runtime and simulation work","Development · 570 routes · three repetitions per route and setting",height=93)
    for r in rows:
        if r["condition"]!="nominal":
            continue
        m=r["method"]
        x,y=r["mean_search_draws"]/1000,r["median_wall_ms"]
        ax.plot(x,y,ls="",marker=MARKERS[m],color=PALETTE[m],ms=6.5,label=m)
        dx,dy={MIN:(8,-9),PROD:(8,8),NPP:(-8,7),PROD_NPP:(-8,-9)}[m]
        ax.annotate(m,(x,y),xytext=(dx,dy),textcoords="offset points",fontsize=7.4,color=NAVY,
                    ha="right" if dx<0 else "left")
    ax.margins(x=.18,y=.28)
    fig.text(.12,.048,"Search time excludes loading, deterministic plan audit and independent validation.",size=7.6)
    return fig


def render(out,release):
    summaries=release["summaries"]
    plots={}
    with plt.rc_context({"font.family":"DejaVu Sans","font.size":8.5,"text.color":NAVY,"axes.labelcolor":NAVY,
                         "axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":SLATE,
                         "pdf.fonttype":42,"svg.fonttype":"none","svg.hashsalt":"prompt10-frozen"}):
        if "e2" in summaries:
            plots["FigS01_reliability_by_target"]=(methods_plot(summaries["e2"],(*BASELINES,*MODES),
                    "Route reliability target","Mean reliability (%)","Validation reliability by search target",
                    "Holdout · 2,321 exposed routes · CON and MWR plans held fixed",
                    ((.90,"0.90"),(.95,"0.95"),(.99,"0.99")),field="target",value="mean_R_pct"),
                    "e2_summary.csv")
        if "e4" in summaries:
            plots["FigS02_robustness_attainment"]=(methods_plot(summaries["e4"],(*BASELINES,*MODES),
                    "Fixed-plan validation condition","Routes attaining Wilson target","Attainment under synthetic waiting-time stress",
                    "Holdout · 2,321 exposed routes per method and condition · target 0.95",
                    (("nominal","Nominal"),("scale125","Wait scale ×1.25"),("sigma125","Log sigma ×1.25"),("copula035","Copula ρ = 0.35")),
                    field="condition",value="wilson_attained"),"e4_summary.csv")
        if "e3" in summaries:
            plots["FigS03_quality_vs_draws"]=(budget_tradeoff(summaries["e3"]),"e3_summary.csv")
        if "e1" in summaries:
            plots["FigS04_paired_screen_effects"]=(paired_forest(release["effects"]),"paired_effects.csv")
        if "e5" in summaries:
            plots["FigS05_runtime_and_work"]=(timing_plot(summaries["e5"]),"e5_summary.csv")
        folder=out/"figures"
        folder.mkdir(parents=True,exist_ok=True)
        ts=datetime(2000,1,1,tzinfo=timezone.utc)
        for stem,(fig,table) in plots.items():
            brief={}
            for ext,metadata in (("png",{"Software":"STaR-EVRP Prompt 10"}),
                                 ("pdf",{"Creator":"STaR-EVRP Prompt 10","CreationDate":ts,"ModDate":ts}),
                                 ("svg",{"Creator":"STaR-EVRP Prompt 10","Date":None})):
                p=folder/f"{stem}.{ext}"
                fig.savefig(p,dpi=400,metadata=metadata,facecolor="white")
                brief[ext]=file_sha(p)
            write_json(folder/(stem+".json"),dict(dpi=400,width_mm=178,source=f"tables/{table}",
                       table_sha256=file_sha(out/"tables"/table),formats=brief))
            plt.close(fig)
    return list(plots)
