/**
 * Sponsors shown on the home page. Listed in slot order: the top strip and the
 * sponsors section both read from here, so a new sponsor appears in both places
 * at once.
 */
export type Sponsor = {
  name: string;
  href: string;
  /** Path or URL to the sponsor's icon. Falls back to their initial. */
  icon?: string;
  /** One or two lines about the sponsor's product, shown under the block. */
  blurb?: string;
};

export const SPONSORS: Sponsor[] = [
  {
    name: 'ANSIMUZ',
    href: 'https://ansimuz.is-a.software/',
    icon: '/ansimuz.png',
  },
];
