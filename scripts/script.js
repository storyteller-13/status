    // Edit the numbers here; each heart's fill and colour follow from them.
    const STATS = [
      ["Spirit", 80],
      ["Vitality", 80],
      ["Clarity", 90],
      ["Happiness", 54],
      ["Optimism", 100],
      ["Agape", 100],
      ["Eros", 1],
    ];

    const SHAPE = "M2 0h3v1h1v1h1V1h1V0h3v1h1v1h1v3h-1v1h-1v1h-1v1h-1v1H8v1H7v1H6v-1H5V9H4V8H3V7H2V6H1V5H0V2h1V1h1z";
    const SHADOW = "M10 0h1v1h-1zM11 1h1v1h-1zM12 2h1v3h-1zM11 5h1v1h-1zM10 6h1v1h-1zM9 7h1v1H9zM8 8h1v1H8zM7 9h1v1H7zM6 10h1v1H6z";
    const SHINE = "M2 1h2v1H2zM1 2h1v2H1z";
    const HEART_ROWS = 11;

    const tier = (value) => (value >= 70 ? "high" : value >= 40 ? "mid" : "low");

    document.getElementById("hud").innerHTML = STATS.map(([name, value], i) => {
      const filledRows = HEART_ROWS * value / 100;
      return `
        <li class="stat tier-${tier(value)}" style="--i: ${i}">
          <svg class="heart" viewBox="-1 -1 15 13" role="img" aria-label="${name}: ${value}%">
            <clipPath id="fill-${i}"><rect x="0" y="${HEART_ROWS - filledRows}" width="13" height="${filledRows}"/></clipPath>
            <path class="heart-outline" d="${SHAPE}" transform="translate(-1 0)"/>
            <path class="heart-outline" d="${SHAPE}" transform="translate(1 0)"/>
            <path class="heart-outline" d="${SHAPE}" transform="translate(0 -1)"/>
            <path class="heart-outline" d="${SHAPE}" transform="translate(0 1)"/>
            <path class="heart-empty" d="${SHAPE}"/>
            <g clip-path="url(#fill-${i})">
              <path class="heart-fill" d="${SHAPE}"/>
              <path class="heart-shadow" d="${SHADOW}"/>
              <path class="heart-shine" d="${SHINE}"/>
            </g>
          </svg>
          <span class="stat-name">${name}</span>
          <span class="stat-value">${value}%</span>
        </li>`;
    }).join("");
