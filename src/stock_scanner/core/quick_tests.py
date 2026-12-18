import logging

from src.stock_scanner.core.paths import configure_environment
from src.stock_scanner.strategies.news_tracker.translator.google_translator import GoogleTranslator

logger = logging.getLogger(__name__)

to_translate = """
Sprott cites a 15- to 20-year timeline for uranium projects to move through the process of identification, permitting and development. Recent uranium production growth has included restarting old mines, but future growth of supplies will increasingly depend on new mining projects. Sprott says Europe’s maximum uranium supply coverage falls from 100% in 2030 to 36% in 2034. In the U.S., coverage is approximately 98% in 2026 and will fall to just 9% in 2033. Utilities will need to contract supply more adequately well ahead of when the uranium is required because new mines cannot be developed rapidly. Higher long-term uranium prices can improve future project economics and encourage investment, but don't imply higher prices guarantee new supply. 

Indeed, record long-term uranium prices, declining future utility coverage and expanding nuclear energy activity are all increasing the urgency regarding utilities securing future uranium supply – and there are opportunities for investors to gain exposure to physical uranium, producers, developers and juniors thanks to Sprott. 

Featured image from Shutterstock.

This content was originally published on Benzinga. Read further disclosures here.

This post contains sponsored content and was created in collaboration with a third-party partner. Benzinga is a publisher and does not provide personalized investment advice or act as a broker or dealer. This content is for informational purposes only and is not intended to be investing advice or an offer or solicitation to buy or sell any security.

An investor should consider the investment objectives, risks, charges and expenses of each fund carefully before investing. To obtain a fund’s Prospectus, which contains this and other information, contact your financial professional, call 1.888.622.1813 or visit SprottETFs.com. Read the Prospectus carefully before investing.
"""


def main() -> None:
    session = GoogleTranslator()
    session.start(headless=False)
    print(session.translate(to_translate))
    input("Naciśnij ENTER, aby zakończyć działanie programu...")
    session.session.close()


if __name__ == "__main__":
    configure_environment()
    main()
