import matplotlib
matplotlib.use('Agg')  # GUI'siz ishlash uchun
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from io import BytesIO
from datetime import datetime


# Shrift sozlamasi
plt.rcParams['font.size'] = 12
plt.rcParams['axes.unicode_minus'] = False


def _style_axis(ax) -> None:
    """Grafik o'qlariga zamonaviy va toza ko'rinish berish."""
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#CCCCCC')
    ax.spines['bottom'].set_color('#CCCCCC')


def _save_figure(fig) -> BytesIO:
    """Matplotlib figurasini PNG formatida BytesIO ga saqlash."""
    buf = BytesIO()
    fig.savefig(
        buf,
        format='png',
        dpi=150,
        bbox_inches='tight',
        facecolor='white',
        edgecolor='none'
    )
    buf.seek(0)
    plt.close(fig)
    return buf


async def create_weekly_orders_chart(data: dict) -> BytesIO:
    """
    Oxirgi 7 kunlik zakazlar — chiziqli grafik.
    data: {"16.11": 5, "17.11": 12, ...}
    """
    fig, ax = plt.subplots(figsize=(10, 5))

    days = list(data.keys())
    counts = list(data.values())
    total = sum(counts)

    ax.plot(
        days, counts, marker='o', linewidth=2.5, color='#2196F3',
        markerfacecolor='white', markeredgewidth=2, markersize=8
    )
    ax.fill_between(days, counts, alpha=0.15, color='#2196F3')

    ax.set_title(
        f"Oxirgi {len(days)} kunlik buyurtmalar (Jami: {total} ta)",
        fontsize=15, fontweight='bold', pad=15
    )
    ax.set_xlabel("Sana", fontsize=12)
    ax.set_ylabel("Buyurtmalar soni", fontsize=12)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    _style_axis(ax)

    # Har bir nuqtaga qiymat yozish
    for day, count in zip(days, counts):
        ax.annotate(
            str(count), (day, count), textcoords="offset points",
            xytext=(0, 10), ha='center', fontsize=11, fontweight='bold',
            color='#1565C0'
        )

    max_val = max(counts) if counts else 0
    ax.set_ylim(bottom=0, top=max(max_val * 1.25, 2))
    plt.tight_layout()
    return _save_figure(fig)


async def create_weekly_users_chart(data: dict, days: int | None = None) -> BytesIO:
    """
    Foydalanuvchilar qo'shilishi dinamikasi — ustunli diagramma.
    data: {"12.11": 2, "13.11": 5, ...}
    """
    period = days or len(data) or 7
    is_long = len(data) > 10
    fig, ax = plt.subplots(figsize=(14 if is_long else 10, 5.5))

    dates = list(data.keys())
    counts = list(data.values())
    total_new = sum(counts)
    avg_daily = (total_new / len(counts)) if counts else 0.0
    max_val = max(counts) if counts else 0

    colors = ['#E8EAF6' if c == 0 else '#5C6BC0' for c in counts]
    bars = ax.bar(
        dates, counts, color=colors, edgecolor='white',
        linewidth=0.8, width=0.65
    )

    # Eng ko'p foydalanuvchi qo'shilgan kunni ajratib ko'rsatish
    if max_val > 0:
        max_idx = counts.index(max_val)
        bars[max_idx].set_color('#00897B')

        for date_label, count in zip(dates, counts):
            if count > 0:
                ax.annotate(
                    str(count), (date_label, count),
                    textcoords="offset points", xytext=(0, 6),
                    ha='center', fontsize=9 if is_long else 11,
                    fontweight='bold', color='#263238'
                )
    else:
        ax.text(
            0.5, 0.5, "Bu davrda yangi foydalanuvchilar yo'q",
            transform=ax.transAxes, ha='center', va='center',
            fontsize=14, color='#78909C'
        )

    ax.set_title(
        f"Oxirgi {period} kunlik yangi foydalanuvchilar\n"
        f"(Jami: {total_new} ta | Kunlik o'rtacha: {avg_daily:.1f} ta)",
        fontsize=14, fontweight='bold', pad=15
    )
    ax.set_xlabel("Sana", fontsize=12)
    ax.set_ylabel("Qo'shilgan foydalanuvchilar", fontsize=12)
    ax.grid(True, axis='y', alpha=0.3, linestyle='--')
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    _style_axis(ax)

    if is_long:
        plt.xticks(rotation=45, ha='right', fontsize=8)
    else:
        plt.xticks(fontsize=10)

    ax.set_ylim(bottom=0, top=max(max_val * 1.25, 2))
    plt.tight_layout()
    return _save_figure(fig)


async def create_category_pie_chart(data: dict) -> BytesIO:
    """
    Kategoriya bo'yicha sotuvlar — doira diagramma.
    data: {"Telefonlar": 50, "Kiyimlar": 30, ...}
    """
    fig, ax = plt.subplots(figsize=(8, 8))

    if not data or not any(data.values()):
        ax.text(
            0.5, 0.5, "Ma'lumot yo'q", ha='center', va='center',
            fontsize=18, color='gray'
        )
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
    else:
        labels = list(data.keys())
        sizes = list(data.values())
        colors = [
            '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF',
            '#FF9F40', '#C9CBCF', '#7BC8A4', '#E7E9ED', '#FF6B6B'
        ]

        wedges, texts, autotexts = ax.pie(
            sizes, labels=labels, autopct='%1.1f%%',
            colors=colors[:len(labels)], startangle=140,
            textprops={'fontsize': 11}
        )

        for autotext in autotexts:
            autotext.set_fontweight('bold')
            autotext.set_fontsize(10)

    ax.set_title(
        "Kategoriya bo'yicha sotuvlar", fontsize=16,
        fontweight='bold', pad=20
    )
    plt.tight_layout()
    return _save_figure(fig)


async def create_monthly_revenue_chart(data: dict) -> BytesIO:
    """
    Oxirgi 30 kunlik daromad — ustunli diagramma.
    data: {"01.11": 500, "02.11": 750, ...}
    """
    fig, ax = plt.subplots(figsize=(14, 6))

    days = list(data.keys())
    revenues = list(data.values())
    total_rev = sum(revenues)
    max_rev = max(revenues) if revenues else 0

    bars = ax.bar(
        days, revenues, color='#4CAF50', alpha=0.85,
        edgecolor='white', linewidth=0.5
    )

    # Eng yuqori ustunni ajratib ko'rsatish
    if max_rev > 0:
        max_idx = revenues.index(max_rev)
        bars[max_idx].set_color('#FF5722')
        bars[max_idx].set_alpha(1.0)

        for day_label, rev in zip(days, revenues):
            if rev > 0:
                ax.annotate(
                    str(rev), (day_label, rev),
                    textcoords="offset points", xytext=(0, 5),
                    ha='center', fontsize=8, fontweight='bold',
                    color='#2E7D32'
                )
    else:
        ax.text(
            0.5, 0.5, "Bu davrda daromad ma'lumotlari yo'q",
            transform=ax.transAxes, ha='center', va='center',
            fontsize=14, color='#78909C'
        )

    ax.set_title(
        f"Oxirgi {len(days)} kunlik daromad (Jami: {total_rev:,} Stars)",
        fontsize=15, fontweight='bold', pad=15
    )
    ax.set_xlabel("Sana", fontsize=12)
    ax.set_ylabel("Daromad (Stars)", fontsize=12)
    ax.grid(True, axis='y', alpha=0.3, linestyle='--')
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    _style_axis(ax)

    # X o'qi labellarini burish
    plt.xticks(rotation=45, ha='right', fontsize=8)
    ax.set_ylim(bottom=0, top=max(max_rev * 1.25, 2))
    plt.tight_layout()
    return _save_figure(fig)


async def create_hourly_orders_chart(data: dict) -> BytesIO:
    """
    Bugungi zakazlar soatlar bo'yicha — ustunli diagramma.
    data: {9: 3, 10: 5, 14: 8, ...}
    """
    fig, ax = plt.subplots(figsize=(12, 5))

    # 0 dan 23 gacha barcha soatlarni to'ldirish
    hours = list(range(24))
    counts = [data.get(h, 0) for h in hours]
    hour_labels = [f"{h:02d}:00" for h in hours]
    max_val = max(counts) if counts else 0

    colors = ['#E3F2FD' if c == 0 else '#2196F3' for c in counts]
    bars = ax.bar(
        hour_labels, counts, color=colors, edgecolor='white',
        linewidth=0.5
    )

    # Eng ko'p zakazli soatni ajratish
    if max_val > 0:
        max_idx = counts.index(max_val)
        bars[max_idx].set_color('#FF5722')

        for h, c in zip(hour_labels, counts):
            if c > 0:
                ax.annotate(
                    str(c), (h, c), textcoords="offset points",
                    xytext=(0, 5), ha='center', fontsize=9,
                    fontweight='bold'
                )

    today = datetime.now().strftime("%d.%m.%Y")
    ax.set_title(
        f"Bugungi buyurtmalar soatlar bo'yicha ({today} | Jami: {sum(counts)} ta)",
        fontsize=14, fontweight='bold', pad=15
    )
    ax.set_xlabel("Soat", fontsize=11)
    ax.set_ylabel("Buyurtmalar soni", fontsize=11)
    ax.grid(True, axis='y', alpha=0.3, linestyle='--')
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    _style_axis(ax)

    plt.xticks(rotation=45, ha='right', fontsize=8)
    ax.set_ylim(bottom=0, top=max(max_val * 1.25, 2))
    plt.tight_layout()
    return _save_figure(fig)


async def create_combined_overview_chart(
    orders_data: dict,
    users_data: dict,
    category_data: dict | None = None
) -> BytesIO:
    """
    Umumiy analitik dashboard diagramma:
    1) Yangi foydalanuvchilar (oxirgi 7 kun)
    2) Buyurtmalar dinamikasi (oxirgi 7 kun)
    3) Kategoriyalar bo'yicha sotuvlar (doira diagramma)
    """
    fig = plt.figure(figsize=(14, 9))
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.05], hspace=0.4, wspace=0.25)

    # 1. Yangi foydalanuvchilar (yuqori chap)
    ax_users = fig.add_subplot(gs[0, 0])
    u_days = list(users_data.keys())
    u_counts = list(users_data.values())
    u_max = max(u_counts) if u_counts else 0
    u_colors = ['#E8EAF6' if c == 0 else '#5C6BC0' for c in u_counts]
    u_bars = ax_users.bar(u_days, u_counts, color=u_colors, edgecolor='white', width=0.6)
    if u_max > 0:
        u_bars[u_counts.index(u_max)].set_color('#00897B')
        for d, c in zip(u_days, u_counts):
            if c > 0:
                ax_users.annotate(
                    str(c), (d, c), textcoords="offset points",
                    xytext=(0, 5), ha='center', fontsize=10, fontweight='bold'
                )
    ax_users.set_title(
        f"Yangi foydalanuvchilar (Jami: {sum(u_counts)} ta)",
        fontsize=13, fontweight='bold', pad=10
    )
    ax_users.set_ylabel("Foydalanuvchilar", fontsize=10)
    ax_users.grid(True, axis='y', alpha=0.3, linestyle='--')
    ax_users.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax_users.set_ylim(bottom=0, top=max(u_max * 1.3, 2))
    _style_axis(ax_users)

    # 2. Buyurtmalar dinamikasi (yuqori o'ng)
    ax_orders = fig.add_subplot(gs[0, 1])
    o_days = list(orders_data.keys())
    o_counts = list(orders_data.values())
    o_max = max(o_counts) if o_counts else 0
    ax_orders.plot(
        o_days, o_counts, marker='o', linewidth=2.5, color='#2196F3',
        markerfacecolor='white', markeredgewidth=2, markersize=7
    )
    ax_orders.fill_between(o_days, o_counts, alpha=0.15, color='#2196F3')
    for d, c in zip(o_days, o_counts):
        ax_orders.annotate(
            str(c), (d, c), textcoords="offset points",
            xytext=(0, 8), ha='center', fontsize=10, fontweight='bold',
            color='#1565C0'
        )
    ax_orders.set_title(
        f"Buyurtmalar dinamikasi (Jami: {sum(o_counts)} ta)",
        fontsize=13, fontweight='bold', pad=10
    )
    ax_orders.set_ylabel("Buyurtmalar", fontsize=10)
    ax_orders.grid(True, alpha=0.3, linestyle='--')
    ax_orders.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax_orders.set_ylim(bottom=0, top=max(o_max * 1.3, 2))
    _style_axis(ax_orders)

    # 3. Kategoriyalar bo'yicha sotuvlar (pastki qism)
    ax_cat = fig.add_subplot(gs[1, :])
    if category_data and any(category_data.values()):
        labels = list(category_data.keys())
        sizes = list(category_data.values())
        pie_colors = [
            '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF',
            '#FF9F40', '#7BC8A4', '#FF6B6B'
        ]
        wedges, texts, autotexts = ax_cat.pie(
            sizes, labels=labels, autopct='%1.1f%%',
            colors=pie_colors[:len(labels)], startangle=140,
            wedgeprops={'width': 0.55, 'edgecolor': 'white'},
            textprops={'fontsize': 11}
        )
        for autotext in autotexts:
            autotext.set_fontweight('bold')
            autotext.set_fontsize(10)
    else:
        ax_cat.text(
            0.5, 0.5, "Kategoriya bo'yicha sotuvlar hali mavjud emas",
            ha='center', va='center', fontsize=13, color='#78909C'
        )
        ax_cat.axis('off')
    ax_cat.set_title(
        "Kategoriya bo'yicha sotuvlar taqsimoti",
        fontsize=13, fontweight='bold', pad=10
    )

    today = datetime.now().strftime("%d.%m.%Y %H:%M")
    fig.suptitle(
        f"Bot Umumiy Analitik Diagrammasi ({today})",
        fontsize=16, fontweight='bold', y=0.98
    )
    return _save_figure(fig)
