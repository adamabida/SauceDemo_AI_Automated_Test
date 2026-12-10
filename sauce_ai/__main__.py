'Command-line interface: python -m sauce_ai --help.'
import argparse
import json
from pathlib import Path
from .config import SUITES
from .storage import Store
from .runner import prepare_run, execute_run, csv_text
from .validation import executable


def main():
    parser=argparse.ArgumentParser(description='Intelligent test automation for SauceDemo')
    sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('serve',help='Open the local interface')
    p.add_argument('--port',type=int,default=8765)
    sub.add_parser('init',help='Import reference cases as drafts')
    p=sub.add_parser('generate',help='Call Gemini for a User Story')
    p.add_argument('--story',required=True)
    p.add_argument('--count',type=int,default=5)
    p=sub.add_parser('review',help='Approve after comparing with scripts')
    p.add_argument('--reviewer',required=True)
    p.add_argument('--ids',nargs='+')
    p.add_argument('--all-reference',action='store_true')
    p.add_argument('--semantic-confirmed',action='store_true')
    p=sub.add_parser('run',help='Execute approved cases only')
    p.add_argument('--suite',choices=('all',)+SUITES,default='all')
    p.add_argument('--browser',choices=('chrome','firefox'),default='chrome')
    p.add_argument('--headed',action='store_true')
    p.add_argument('--ids',nargs='+')
    p=sub.add_parser('export',help='Export all cases and their statuses')
    p.add_argument('--output',required=True)
    sub.add_parser('check',help='Check approved cases and catalogue coverage')
    args=parser.parse_args()
    try:
        if args.command=='serve':
            from .server import serve
            serve(args.port)
            return 0
        store=Store()
        if args.command=='init':
            print(f'{store.seed()} reference cases imported as drafts.')
        elif args.command=='generate':
            from .gemini import generate
            print(f'{len(generate(store,args.story,args.count))} Gemini cases saved for review.')
        elif args.command=='review':
            ids=[c['id'] for c in store.cases() if c.get('origin')=='reference'] if args.all_reference else args.ids
            store.review(ids,args.reviewer,semantic_confirmed=args.semantic_confirmed)
            print(f'{len(ids)} cases approved.')
        elif args.command=='run':
            run=execute_run(store,prepare_run(store,args.suite,args.browser,args.ids,args.headed))
            print(json.dumps({k:run[k] for k in ('id','status','planned','counts','seconds')},ensure_ascii=False,indent=2))
            print('Report: reports/'+run['id']+'/report.html')
            return 0 if run['status']=='passed' else 1
        elif args.command=='export':
            path=Path(args.output)
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(csv_text(store.cases()) if path.suffix=='.csv' else json.dumps(store.cases(),ensure_ascii=False,indent=2),encoding='utf-8')
            print('Export created: '+str(path))
        elif args.command=='check':
            approved=[c for c in store.cases() if c.get('status')=='approved']
            for case in approved:
                executable(case,store.stories())
            print(json.dumps({'approved':len(approved),'functional_automation_ids':len({c['automation_id'] for c in approved if c['suite']=='functional'}),
                              'suites':sorted({c['suite'] for c in approved}),
                              'techniques':sorted({c['technique'] for c in approved})},ensure_ascii=False,indent=2))
        return 0
    except (ValueError,OSError) as exc:
        parser.exit(1,'Error: '+str(exc)+'\n')


if __name__=='__main__':
    raise SystemExit(main())
